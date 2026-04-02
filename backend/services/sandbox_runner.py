"""
Sandbox Runner Service
──────────────────────
Runs an approved model's Docker container with user input,
captures the output (text, image, video, excel, etc.) and returns it.

Protocol contract between the platform and model containers:
  ─ Input is written to /sandbox/input.txt inside the container
  ─ Container runs, processes the input, writes output to /sandbox/output/
  ─ Output files detected by extension:
      .txt, .json, .md, .csv  → text
      .png, .jpg, .jpeg, .gif, .webp, .svg → image
      .mp4, .webm, .avi, .mov  → video
      .xlsx, .xls → excel
      .pdf → pdf
  ─ If no output files, stdout is captured as text
"""

import asyncio
import base64
import json
import os
import uuid
import shutil
import time
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any


SANDBOX_WORK_DIR = "/app/sandbox_runs"
CONTAINER_TIMEOUT = 120  # max seconds for sandbox execution
CONTAINER_MEM = "512m"
CONTAINER_CPUS = "1"

# Map file extensions to output types
EXT_TO_TYPE = {
    ".txt": "text", ".json": "text", ".md": "text", ".csv": "text",
    ".log": "text", ".xml": "text", ".html": "text",
    ".png": "image", ".jpg": "image", ".jpeg": "image",
    ".gif": "image", ".webp": "image", ".svg": "image",
    ".mp4": "video", ".webm": "video", ".avi": "video", ".mov": "video",
    ".wav": "audio", ".mp3": "audio", ".ogg": "audio", ".flac": "audio",
    ".aac": "audio", ".m4a": "audio",
    ".xlsx": "excel", ".xls": "excel",
    ".pdf": "pdf",
}


@dataclass
class SandboxOutput:
    output_type: str = "text"                     # text | image | video | audio | excel | pdf | error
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
    "video": "video/mp4",
    "audio": "audio/wav",
    "excel": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "pdf": "application/pdf",
}

EXT_MIME = {
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
    ".gif": "image/gif", ".webp": "image/webp", ".svg": "image/svg+xml",
    ".mp4": "video/mp4", ".webm": "video/webm", ".avi": "video/x-msvideo",
    ".mov": "video/quicktime",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ".xls": "application/vnd.ms-excel",
    ".pdf": "application/pdf",
    ".wav": "audio/wav", ".mp3": "audio/mpeg", ".ogg": "audio/ogg",
    ".flac": "audio/flac", ".aac": "audio/aac", ".m4a": "audio/mp4",
    ".json": "application/json", ".csv": "text/csv", ".html": "text/html",
    ".xml": "application/xml",
}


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
        cp_out_cmd = f"docker cp {container_name}:/sandbox/output/. {output_dir}/"
        await _run(cp_out_cmd, timeout=30)

        # ── 5. Scan output directory for files ────────────────────
        output_files = []
        if os.path.isdir(output_dir):
            for fname in os.listdir(output_dir):
                fpath = os.path.join(output_dir, fname)
                if os.path.isfile(fpath) and os.path.getsize(fpath) > 0:
                    ext = os.path.splitext(fname)[1].lower()
                    otype = EXT_TO_TYPE.get(ext, "text")
                    output_files.append((fname, fpath, ext, otype))

        if output_files:
            # Pick the most "interesting" output (prefer non-text)
            priority = {"video": 0, "audio": 1, "image": 2, "excel": 3, "pdf": 4, "text": 5}
            output_files.sort(key=lambda x: priority.get(x[3], 99))
            fname, fpath, ext, otype = output_files[0]

            result.filename = fname
            result.output_type = otype
            result.mime_type = EXT_MIME.get(ext, "application/octet-stream")

            if otype == "text":
                with open(fpath, "r", encoding="utf-8", errors="replace") as f:
                    result.content = f.read()[:100000]
            else:
                with open(fpath, "rb") as f:
                    raw = f.read(50_000_000)  # 50 MB limit
                result.content = base64.b64encode(raw).decode("ascii")
        else:
            # No output files — use stdout as text
            result.output_type = "text"
            result.mime_type = "text/plain"
            result.content = stdout.strip()[:100000] if stdout.strip() else "(No output)"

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
