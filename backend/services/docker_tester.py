"""
Docker Testing Service
─────────────────────
Receives a Dockerfile (as bytes), builds an image, runs a health-check
container, and returns structured pass/fail results.

The backend container must have the Docker CLI installed and the host
Docker socket mounted (see docker-compose.yml volume).
"""

import asyncio
import os
import uuid
import shutil
from datetime import datetime
from dataclasses import dataclass, field
from typing import List, Optional


DOCKER_TEST_DIR = os.getenv("DOCKER_TEST_DIR", "/app/docker_tests")
if os.name == 'nt' and DOCKER_TEST_DIR == "/app/docker_tests":
    DOCKER_TEST_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docker_tests"))

CONTAINER_TIMEOUT = 60  # seconds to wait for the container


@dataclass
class DockerTestResult:
    success: bool = False
    image_tag: str = ""
    build_log: str = ""
    run_log: str = ""
    errors: List[str] = field(default_factory=list)
    error_summary: str = ""
    image_kept: bool = False  # True if the image was preserved for sandbox use


async def _run(cmd: str, cwd: str | None = None, timeout: int = 120) -> tuple[int, str, str]:
    """Execute a shell command asynchronously and return (returncode, stdout, stderr)."""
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
        return -1, "", f"Command timed out after {timeout}s"
    return proc.returncode or 0, stdout.decode(errors="replace"), stderr.decode(errors="replace")


def _parse_errors(build_stderr: str, run_stderr: str, run_stdout: str) -> List[str]:
    """Extract a human-readable list of errors from Docker build/run output."""
    errors: List[str] = []

    # ── Build errors ──
    for line in build_stderr.splitlines():
        ll = line.strip().lower()
        if any(kw in ll for kw in ("error", "failed", "cannot", "not found", "no such", "permission denied")):
            errors.append(f"[BUILD] {line.strip()}")

    # ── Run errors ──
    combined = run_stderr + "\n" + run_stdout
    for line in combined.splitlines():
        ll = line.strip().lower()
        if any(kw in ll for kw in (
            "error", "exception", "traceback", "failed", "cannot",
            "not found", "no module", "import", "permission denied",
            "killed", "oom", "segfault", "panic",
        )):
            errors.append(f"[RUN] {line.strip()}")

    return errors


async def test_docker_image(
    dockerfile_bytes: bytes,
    model_name: str,
    test_id: str | None = None,
    keep_on_success: bool = True,
) -> DockerTestResult:
    """
    1. Write the Dockerfile to a temp directory
    2. `docker build` the image
    3. `docker run` the container for a short health check
    4. Collect logs and errors
    5. If success and keep_on_success, re-tag as permanent image; else clean up
    """
    result = DockerTestResult()
    test_id = test_id or uuid.uuid4().hex[:12]
    tag = f"aimarket-test-{test_id}"
    permanent_tag = f"aimarket-model-{test_id}"
    result.image_tag = tag
    workdir = os.path.join(DOCKER_TEST_DIR, test_id)

    try:
        os.makedirs(workdir, exist_ok=True)

        # ── 1. Save Dockerfile ──────────────────────────────────
        df_path = os.path.join(workdir, "Dockerfile")
        with open(df_path, "wb") as f:
            f.write(dockerfile_bytes)

        # ── 2. Build ────────────────────────────────────────────
        build_cmd = f"docker buildx build --load -t {tag} --no-cache --network=host {workdir}"
        rc_build, build_stdout, build_stderr = await _run(build_cmd, cwd=workdir, timeout=300)
        result.build_log = (build_stdout + "\n" + build_stderr).strip()

        if rc_build != 0:
            result.errors = _parse_errors(build_stderr, "", "")
            if not result.errors:
                result.errors = [f"[BUILD] Docker build exited with code {rc_build}"]
            result.error_summary = (
                f"Docker build failed for '{model_name}'. "
                f"Found {len(result.errors)} error(s). "
                "Please check your Dockerfile and dependencies."
            )
            return result

        # ── 3. Run health check ─────────────────────────────────
        run_cmd = (
            f"docker run --rm --name {tag}-run "
            f"--memory=4096m --cpus=1 "               # resource limits
            f"--network=none "                        # no network for safety
            f"{tag} "
            f"timeout {CONTAINER_TIMEOUT} sh -c "
            f"'echo HEALTHCHECK_OK && sleep 2'"       # basic liveness probe
        )
        rc_run, run_stdout, run_stderr = await _run(run_cmd, timeout=CONTAINER_TIMEOUT + 30)
        result.run_log = (run_stdout + "\n" + run_stderr).strip()

        if rc_run != 0 or "HEALTHCHECK_OK" not in run_stdout:
            result.errors = _parse_errors("", run_stderr, run_stdout)
            if not result.errors:
                result.errors = [f"[RUN] Container exited with code {rc_run}"]
            result.error_summary = (
                f"Docker container for '{model_name}' started but failed the health check. "
                f"Found {len(result.errors)} error(s). "
                "Please ensure the container can start successfully."
            )
            return result

        # ── 4. All good ─────────────────────────────────────────
        result.success = True

        # Re-tag as permanent image for sandbox use
        if keep_on_success:
            await _run(f"docker tag {tag} {permanent_tag}", timeout=15)
            result.image_tag = permanent_tag
            result.image_kept = True

        return result

    except Exception as exc:
        result.errors = [f"[SYSTEM] {str(exc)}"]
        result.error_summary = f"Unexpected error while testing Docker image: {exc}"
        return result

    finally:
        # ── 5. Cleanup ──────────────────────────────────────────
        # Remove container if still running
        await _run(f"docker rm -f {tag}-run 2>/dev/null", timeout=10)
        # Remove the test tag (permanent tag kept if success + keep_on_success)
        await _run(f"docker rmi -f {tag} 2>/dev/null", timeout=30)
        # If test failed, also remove permanent tag
        if not result.success:
            await _run(f"docker rmi -f {permanent_tag} 2>/dev/null", timeout=30)
        # Remove temp directory
        try:
            shutil.rmtree(workdir, ignore_errors=True)
        except Exception:
            pass


async def load_docker_image(tar_path: str) -> tuple[bool, str, str]:
    """
    Run `docker load -i <tar_path>` and return (success, image_tag, log).
    Parses the loaded image tag from Docker's output.
    """
    import re
    rc, stdout, stderr = await _run(f"docker load -i {tar_path}", timeout=600)
    log = (stdout + "\n" + stderr).strip()
    if rc != 0:
        return False, "", log
    image_tag: str | None = None
    for line in log.splitlines():
        m = re.search(r"Loaded image(?:\s+ID)?:\s+(\S+)", line, re.IGNORECASE)
        if m:
            image_tag = m.group(1).strip()
            break
    if not image_tag:
        return False, "", f"Could not parse image tag from docker load output:\n{log}"
    return True, image_tag, log


async def test_prebuilt_image(
    image_tag: str,
    model_name: str,
    test_id: str | None = None,
    input_types: list[str] | None = None,
) -> DockerTestResult:
    """
    End-to-end test of a pre-built Docker image:
      1. Inject /sandbox/input.txt with a dummy prompt
      2. Run the actual CMD (not overriding it)
      3. Extract /sandbox/output/ and check for any output files
      4. Accept if container exits 0 AND produces output OR non-empty stdout
    This catches real model errors (missing deps, broken script, wrong I/O paths).
    """
    result = DockerTestResult()
    result.image_tag = image_tag
    result.image_kept = True   # image is already loaded; kept regardless
    test_id = test_id or uuid.uuid4().hex[:12]
    container_name = f"aimarket-test-{test_id}"
    workdir = os.path.join(DOCKER_TEST_DIR, test_id)
    result.build_log = (
        f"Developer pre-built image loaded: {image_tag}\n"
        f"Skipping build step — running end-to-end I/O test..."
    )
    try:
        os.makedirs(workdir, exist_ok=True)
        output_dir = os.path.join(workdir, "output")
        os.makedirs(output_dir, exist_ok=True)

        # Build staging sandbox dir with dummy input tailored to the model's input types
        staging_sandbox = os.path.join(workdir, "staging", "sandbox", "output")
        os.makedirs(staging_sandbox, exist_ok=True)
        input_types = (input_types or []) if isinstance(input_types, list) else []
        has_image = "image" in input_types
        has_audio = "audio" in input_types
        has_csv = "csv" in input_types
        has_text = (not input_types) or "text" in input_types

        input_file = os.path.join(workdir, "staging", "sandbox", "input.txt")

        if has_image:
            # Generate a minimal 1x1 white PNG (valid image for testing)
            test_img_path = os.path.join(workdir, "staging", "sandbox", "input_image.png")
            _write_minimal_png(test_img_path)
            if has_text:
                with open(input_file, "w") as f:
                    f.write("Remove the background from /sandbox/input_image.png")
            else:
                with open(input_file, "w") as f:
                    f.write("/sandbox/input_image.png")
        elif has_audio:
            test_audio_path = os.path.join(workdir, "staging", "sandbox", "input_audio.wav")
            _write_minimal_wav(test_audio_path)
            if has_text:
                with open(input_file, "w") as f:
                    f.write("Transcribe /sandbox/input_audio.wav")
            else:
                with open(input_file, "w") as f:
                    f.write("/sandbox/input_audio.wav")
        elif has_csv:
            test_csv_path = os.path.join(workdir, "staging", "sandbox", "input_data.csv")
            with open(test_csv_path, "w") as f:
                f.write("f1,f2,f3,f4,f5,f6,f7,f8,f9,f10\n5.1,3.5,1.4,0.2,0.5,0.8,2.1,0.3,1.2,0.9\n6.2,2.9,4.3,1.3,0.7,1.2,3.0,0.5,2.1,1.5\n5.9,3.0,5.1,1.8,0.3,0.6,1.8,0.2,0.9,0.7\n")
            if has_text:
                with open(input_file, "w") as f:
                    f.write("Analyze /sandbox/input_data.csv")
            else:
                with open(input_file, "w") as f:
                    f.write("/sandbox/input_data.csv")
        else:
            with open(input_file, "w") as f:
                f.write("Hello, this is a platform automated test. Please process this text.")

        # Write empty params.json (auto-test uses defaults)
        import json
        params_file = os.path.join(workdir, "staging", "sandbox", "params.json")
        with open(params_file, "w") as f:
            json.dump({}, f)

        # 1. Create container
        rc, stdout, stderr = await _run(
            f"docker create --name {container_name} "
            f"--memory=4096m --cpus=1 --network=none {image_tag}",
            timeout=30,
        )
        if rc != 0:
            result.errors = [f"[CREATE] {stderr.strip() or stdout.strip()}"]
            result.error_summary = (
                f"Could not create container from the uploaded image for '{model_name}'. "
                "Make sure the image was saved correctly with docker save."
            )
            return result

        # 2. Inject /sandbox (with input.txt + empty output/)
        staging_dir = os.path.join(workdir, "staging", "sandbox")
        rc, _, stderr = await _run(
            f"docker cp {staging_dir} {container_name}:/", timeout=15
        )
        if rc != 0:
            result.errors = [f"[COPY_IN] {stderr.strip()}"]
            result.error_summary = f"Failed to inject /sandbox/input.txt into container for '{model_name}'."
            return result

        # 3. Run the actual model CMD
        rc_run, run_stdout, run_stderr = await _run(
            f"docker start -a {container_name}", timeout=CONTAINER_TIMEOUT + 30
        )
        result.run_log = (run_stdout + "\n" + run_stderr).strip()

        # 4. Extract output regardless of exit code
        await _run(f"docker cp {container_name}:/sandbox/output/. {output_dir}/", timeout=15)

        # 5. Check results
        output_files = [
            f for f in os.listdir(output_dir)
            if os.path.isfile(os.path.join(output_dir, f)) and os.path.getsize(os.path.join(output_dir, f)) > 0
        ] if os.path.isdir(output_dir) else []

        has_files = bool(output_files)

        if rc_run != 0:
            # Container crashed — only pass if it actually wrote output FILES.
            # Stdout alone (e.g. "Loading model...") does NOT count as valid output;
            # it's just logging that happened before the crash.
            result.errors = _parse_errors("", run_stderr, run_stdout)
            if not result.errors:
                result.errors = [f"[RUN] Container exited with code {rc_run}"]
            if has_files:
                # Model crashed but still wrote output files — accept with a warning
                result.run_log = (
                    f"[WARNING] Container exited {rc_run} but produced output files — accepted.\n"
                    + result.run_log
                )
                result.errors = []
                result.success = True
            else:
                result.error_summary = (
                    f"Model '{model_name}' crashed during the automated test (exit code {rc_run}) "
                    "and produced no output files in /sandbox/output/.\n\n"
                    "Common causes:\n"
                    "• Missing dependencies (check your Dockerfile installs everything)\n"
                    "• Network calls at runtime (containers run with --network=none)\n"
                    "• Model files not baked into the image (download during build, not run)\n"
                    "• Wrong I/O paths (read /sandbox/input.txt, write to /sandbox/output/)\n\n"
                    "Check the run log below for the full error traceback."
                )
                return result
        else:
            if not has_files and not run_stdout.strip():
                result.errors = ["[RUN] Container exited 0 but wrote nothing to /sandbox/output/ and stdout was empty"]
                result.error_summary = (
                    f"Model '{model_name}' ran successfully but produced no output. "
                    "Make sure your script writes at least one file to /sandbox/output/."
                )
                return result
            result.success = True

        return result

    except Exception as exc:
        result.errors = [f"[SYSTEM] {str(exc)}"]
        result.error_summary = f"Unexpected error testing image '{model_name}': {exc}"
        return result
    finally:
        await _run(f"docker rm -f {container_name} 2>/dev/null", timeout=10)
        if not result.success:
            await _run(f"docker rmi -f {image_tag} 2>/dev/null", timeout=30)
        try:
            shutil.rmtree(workdir, ignore_errors=True)
        except Exception:
            pass


def _write_minimal_png(path: str) -> None:
    """Write a minimal valid 1x1 white PNG file (67 bytes)."""
    import struct, zlib
    def chunk(ctype: bytes, data: bytes) -> bytes:
        c = ctype + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)
    header = b"\x89PNG\r\n\x1a\n"
    ihdr = chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))  # 1x1, RGB=2
    idat = chunk(b"IDAT", zlib.compress(b"\x00\xff\xff\xff"))  # white pixel
    iend = chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(header + ihdr + idat + iend)


def _write_minimal_wav(path: str) -> None:
    """Write a minimal valid WAV file (44 bytes + silence samples)."""
    import struct
    sample_rate = 44100
    num_channels = 1
    bits_per_sample = 16
    num_samples = sample_rate  # 1 second
    data_size = num_samples * num_channels * bits_per_sample // 8
    with open(path, "wb") as f:
        f.write(b"RIFF")
        f.write(struct.pack("<I", 36 + data_size))
        f.write(b"WAVE")
        f.write(b"fmt ")
        f.write(struct.pack("<IHHIIHH", 16, 1, num_channels, sample_rate,
                            sample_rate * num_channels * bits_per_sample // 8,
                            num_channels * bits_per_sample // 8,
                            bits_per_sample))
        f.write(b"data")
        f.write(struct.pack("<I", data_size))
        f.write(b"\x00" * data_size)
