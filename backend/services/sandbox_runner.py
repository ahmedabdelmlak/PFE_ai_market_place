"""
Sandbox Runner Service
──────────────────────
Runs an approved model's Docker container with user input,
captures the output (text, image, audio, excel, etc.) and returns it.

Protocol contract between the platform and model containers:
  ─ Input is written to /sandbox/input.txt inside the container
  ─ Container runs, processes the input, writes output to /sandbox/output/
  ─ Output files detected by extension:
            .txt, .json, .md → text
      .png, .jpg, .jpeg, .gif, .webp, .svg → image
            .csv → csv
      .xlsx, .xls → excel
      .pdf → pdf
  ─ If no output files, stdout is captured as text
"""

import asyncio
import base64
import json
import os
import re
import uuid
import shutil
import time
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any


SANDBOX_WORK_DIR = os.getenv("SANDBOX_WORK_DIR", "/app/sandbox_runs")
if os.name == 'nt' and SANDBOX_WORK_DIR == "/app/sandbox_runs":
    SANDBOX_WORK_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "sandbox_runs"))
CONTAINER_TIMEOUT = 120  # max seconds for sandbox execution
CONTAINER_MEM = "4096m"
CONTAINER_CPUS = "1"

# Map file extensions to output types
EXT_TO_TYPE = {
    ".txt": "text", ".json": "text", ".md": "text",
    ".log": "text", ".xml": "text", ".html": "text",
    ".png": "image", ".jpg": "image", ".jpeg": "image",
    ".gif": "image", ".webp": "image", ".svg": "image",
    ".wav": "audio", ".mp3": "audio", ".ogg": "audio", ".flac": "audio",
    ".aac": "audio", ".m4a": "audio",
    ".csv": "csv",
    ".xlsx": "excel", ".xls": "excel",
    ".pdf": "pdf",
    ".joblib": "file", ".pkl": "file", ".pickle": "file", ".h5": "file", ".pt": "file", ".pth": "file",
}


@dataclass
class SandboxOutput:
    output_type: str = "text"                     # text | image | audio | csv | excel | pdf | error
    content: str = ""                             # text content or base64-encoded binary
    filename: Optional[str] = None                # original filename for downloads
    mime_type: str = "text/plain"
    stdout: str = ""                              # raw container stdout
    stderr: str = ""                              # raw container stderr
    latency_ms: int = 0
    success: bool = True
    error: str = ""


MIME_MAP = {
    "text": "text/plain",
    "image": "image/png",
    "audio": "audio/wav",
    "csv": "text/csv",
    "excel": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "pdf": "application/pdf",
    "file": "application/octet-stream",
}

EXT_MIME = {
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
    ".gif": "image/gif", ".webp": "image/webp", ".svg": "image/svg+xml",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ".xls": "application/vnd.ms-excel",
    ".pdf": "application/pdf",
    ".wav": "audio/wav", ".mp3": "audio/mpeg", ".ogg": "audio/ogg",
    ".flac": "audio/flac", ".aac": "audio/aac", ".m4a": "audio/mp4",
    ".json": "application/json", ".csv": "text/csv", ".html": "text/html",
    ".xml": "application/xml",
    ".joblib": "application/octet-stream", ".pkl": "application/octet-stream",
    ".pickle": "application/octet-stream", ".h5": "application/octet-stream",
    ".pt": "application/octet-stream", ".pth": "application/octet-stream",
}


WORD_RE = re.compile(r"\b[\w'-]+\b", re.UNICODE)


def _first_word_positions(text: str) -> dict[str, int]:
    positions: dict[str, int] = {}
    for index, match in enumerate(WORD_RE.finditer(text or "")):
        word = match.group(0).casefold()
        positions.setdefault(word, index)
    return positions


def _json_key_text_position(key: Any, positions: dict[str, int]) -> int | None:
    if not isinstance(key, str):
        return None

    normalized_key = key.casefold()
    if normalized_key in positions:
        return positions[normalized_key]

    key_words = [match.group(0).casefold() for match in WORD_RE.finditer(key)]
    found_positions = [positions[word] for word in key_words if word in positions]
    return min(found_positions) if found_positions else None


def _reorder_json_by_input_text(value: Any, positions: dict[str, int]) -> tuple[Any, bool]:
    if isinstance(value, list):
        changed = False
        reordered_items = []
        for item in value:
            reordered_item, item_changed = _reorder_json_by_input_text(item, positions)
            reordered_items.append(reordered_item)
            changed = changed or item_changed
        return reordered_items, changed

    if not isinstance(value, dict):
        return value, False

    changed = False
    items = []
    for original_index, (key, item_value) in enumerate(value.items()):
        reordered_value, value_changed = _reorder_json_by_input_text(item_value, positions)
        text_position = _json_key_text_position(key, positions)
        items.append((text_position, original_index, key, reordered_value))
        changed = changed or value_changed

    ordered_items = sorted(
        items,
        key=lambda item: (
            item[0] is None,
            item[0] if item[0] is not None else item[1],
            item[1],
        ),
    )
    changed = changed or [item[2] for item in ordered_items] != [item[2] for item in items]
    return {key: item_value for _, _, key, item_value in ordered_items}, changed


def _reorder_json_content_by_input_text(content: str, user_input: str) -> str:
    positions = _first_word_positions(user_input)
    if not positions:
        return content

    try:
        parsed = json.loads(content)
    except json.JSONDecodeError:
        return content

    reordered, changed = _reorder_json_by_input_text(parsed, positions)
    if not changed:
        return content

    return json.dumps(reordered, ensure_ascii=False, indent=2)


async def _run(cmd: str, cwd: str | None = None, timeout: int = 180) -> tuple[int, str, str]:
    proc = await asyncio.create_subprocess_shell(
        cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        cwd=cwd,
    )
    try:
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except asyncio.TimeoutError:
        proc.kill()
        await proc.communicate()
        return -1, "", f"Container timed out after {timeout}s"
    return proc.returncode or 0, stdout.decode(errors="replace"), stderr.decode(errors="replace")


async def run_sandbox(
    docker_image_tag: str,
    user_input: str,
    params: Dict[str, Any] | None = None,
    run_id: str | None = None,
    input_file_bytes: bytes | None = None,
    input_file_name: str | None = None,
) -> SandboxOutput:
    """
    Uses docker create + docker cp pattern (robust for Docker-socket DinD):
      1. Write user input to a local temp file
      2. docker create  — create the container (not started)
      3. docker cp      — inject /sandbox/input.txt into the container
      4. docker start -a — run and wait for exit (captures stdout/stderr)
      5. docker cp      — extract /sandbox/output/ from the container
      6. Scan output files and return result
      7. docker rm      — cleanup
    """
    result = SandboxOutput()
    run_id = run_id or uuid.uuid4().hex[:12]
    container_name = f"aimarket-sandbox-{run_id}"
    workdir = os.path.join(SANDBOX_WORK_DIR, run_id)
    output_dir = os.path.join(workdir, "output")

    t0 = time.time()

    try:
        os.makedirs(workdir, exist_ok=True)
        os.makedirs(output_dir, exist_ok=True)

        # Build a local staging directory with /sandbox structure
        # so we can docker cp the whole directory into the container
        staging_sandbox = os.path.join(workdir, "staging", "sandbox", "output")
        os.makedirs(staging_sandbox, exist_ok=True)
        input_file = os.path.join(workdir, "staging", "sandbox", "input.txt")
        with open(input_file, "w", encoding="utf-8") as f:
            f.write(user_input)

        if input_file_bytes and input_file_name:
            extra_file_path = os.path.join(workdir, "staging", "sandbox", os.path.basename(input_file_name))
            with open(extra_file_path, "wb") as f_bin:
                f_bin.write(input_file_bytes)

        # Write params.json (model-specific parameters like voice, language, etc.)
        params_file = os.path.join(workdir, "staging", "sandbox", "params.json")
        with open(params_file, "w", encoding="utf-8") as f:
            json.dump(params or {}, f)

        # ── 1. Create container (stopped) ─────────────────────────
        create_cmd = (
            f"docker create --name {container_name} "
            f"--memory={CONTAINER_MEM} --cpus={CONTAINER_CPUS} "
            f"--network=none "
            f"{docker_image_tag}"
        )
        rc, stdout, stderr = await _run(create_cmd, timeout=30)
        if rc != 0:
            result.success = False
            result.output_type = "error"
            result.error = f"Failed to create container: {stderr.strip()}"
            result.content = result.error
            return result

        # ── 2. Inject /sandbox directory via docker cp ────────────
        # Copies the entire staging/sandbox/ dir (with input.txt + output/)
        # into the container root, creating /sandbox/ automatically
        staging_dir = os.path.join(workdir, "staging", "sandbox")
        cp_in_cmd = f"docker cp {staging_dir} {container_name}:/"
        rc, _, stderr = await _run(cp_in_cmd, timeout=15)
        if rc != 0:
            result.success = False
            result.output_type = "error"
            result.error = f"Failed to inject input: {stderr.strip()}"
            result.content = result.error
            return result

        # ── 3. Start container and wait for it to finish ──────────
        start_cmd = f"docker start -a {container_name}"
        rc, stdout, stderr = await _run(start_cmd, timeout=CONTAINER_TIMEOUT + 30)

        result.stdout = stdout[:50000]
        result.stderr = stderr[:50000]
        result.latency_ms = int((time.time() - t0) * 1000)

        if rc != 0 and rc != -1:
            result.success = False
            result.output_type = "error"
            result.error = stderr[:2000] if stderr.strip() else f"Container exited with code {rc}"
            result.content = result.error
            return result

        if rc == -1:
            result.success = False
            result.output_type = "error"
            result.error = "Container execution timed out"
            result.content = result.error
            return result

        # ── 4. Extract output files via docker cp ─────────────────
        # Copy from /sandbox/output/ (protocol-compliant models)
        cp_out_cmd = f"docker cp {container_name}:/sandbox/output/. {output_dir}/"
        await _run(cp_out_cmd, timeout=30)

        # Copy from /sandbox/ itself (catch models that write files
        # directly in /sandbox/ instead of /sandbox/output/)
        sandbox_raw_dir = os.path.join(workdir, "sandbox_full")
        os.makedirs(sandbox_raw_dir, exist_ok=True)
        cp_sandbox_cmd = f"docker cp {container_name}:/sandbox/. {sandbox_raw_dir}/"
        await _run(cp_sandbox_cmd, timeout=30)

        # ── 5. Scan primary directories first ──────────────────────
        KNOWN_INPUT_FILES = {
            "input.txt", "params.json",
            *(os.path.basename(input_file_name) for _ in [0] if input_file_name),
        }
        output_files = []
        primary_dirs = [output_dir, sandbox_raw_dir]

        for scan_dir in primary_dirs:
            if os.path.isdir(scan_dir):
                for fname in os.listdir(scan_dir):
                    fpath = os.path.join(scan_dir, fname)
                    if os.path.isfile(fpath) and os.path.getsize(fpath) > 0:
                        if fname.startswith('.') or fname in ['requirements.txt', 'Dockerfile']:
                            continue
                        if fname in KNOWN_INPUT_FILES:
                            continue
                        ext = os.path.splitext(fname)[1].lower()
                        otype = EXT_TO_TYPE.get(ext, "file")
                        output_files.append((fname, fpath, ext, otype))

        # ── 6. Fallback: only scan /app and /tmp if primary dirs are empty ──
        if not output_files:
            app_output_dir = os.path.join(workdir, "app_output")
            os.makedirs(app_output_dir, exist_ok=True)
            await _run(f"docker cp {container_name}:/app/. {app_output_dir}/", timeout=30)

            tmp_output_dir = os.path.join(workdir, "tmp_output")
            os.makedirs(tmp_output_dir, exist_ok=True)
            await _run(f"docker cp {container_name}:/tmp/. {tmp_output_dir}/", timeout=30)

            for scan_dir in [app_output_dir, tmp_output_dir]:
                if os.path.isdir(scan_dir):
                    for fname in os.listdir(scan_dir):
                        fpath = os.path.join(scan_dir, fname)
                        if os.path.isfile(fpath) and os.path.getsize(fpath) > 0:
                            if fname.startswith('.') or fname in ['requirements.txt', 'Dockerfile']:
                                continue
                            ext = os.path.splitext(fname)[1].lower()
                            otype = EXT_TO_TYPE.get(ext, "file")
                            output_files.append((fname, fpath, ext, otype))

        if output_files:
            video_exts = {".mp4", ".webm", ".avi", ".mov"}
            if any(ext in video_exts for _, _, ext, _ in output_files):
                result.success = False
                result.output_type = "error"
                result.error = "Video outputs are not supported on this platform. Please return text, image, audio, csv, excel, or pdf."
                result.content = result.error
                return result

            # Pick the most "interesting" output (prefer non-text files)
            priority = {"audio": 0, "image": 1, "csv": 2, "excel": 3, "pdf": 4, "file": 5, "text": 6}
            output_files.sort(key=lambda x: priority.get(x[3], 99))
            fname, fpath, ext, otype = output_files[0]

            result.filename = fname
            result.output_type = otype
            result.mime_type = EXT_MIME.get(ext, "application/octet-stream")

            if otype == "text":
                with open(fpath, "r", encoding="utf-8", errors="replace") as f:
                    result.content = f.read()[:100000]
                if ext == ".json":
                    result.content = _reorder_json_content_by_input_text(result.content, user_input)
            else:
                # Binary file (image, audio, csv, excel, pdf, or generic file)
                with open(fpath, "rb") as f:
                    raw = f.read(50_000_000)  # 50 MB limit
                result.content = base64.b64encode(raw).decode("ascii")
        else:
            # No output files — use stdout as text
            result.output_type = "text"
            result.mime_type = "text/plain"
            result.content = stdout.strip()[:100000] if stdout.strip() else "(No output)"
            result.content = _reorder_json_content_by_input_text(result.content, user_input)

        result.success = True
        return result

    except Exception as exc:
        result.success = False
        result.output_type = "error"
        result.error = str(exc)
        result.content = f"Sandbox error: {exc}"
        result.latency_ms = int((time.time() - t0) * 1000)
        return result

    finally:
        # Cleanup container
        await _run(f"docker rm -f {container_name} 2>/dev/null", timeout=10)
        # Cleanup work directory
        try:
            shutil.rmtree(workdir, ignore_errors=True)
        except Exception:
            pass
