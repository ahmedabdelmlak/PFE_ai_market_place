"""
Docker management module — checks Docker installation, pulls images, runs containers.
All Docker operations are abstracted so the user never sees Docker directly.
Provides clear, user-friendly error messages for every failure scenario.
"""

import subprocess
import os
import shutil
from typing import Optional, Tuple

# Suppress console windows on Windows
_CREATE_FLAGS = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0


def _run_cmd(cmd: list, timeout: int = 15) -> subprocess.CompletedProcess:
    """Run a subprocess with proper Windows flags."""
    return subprocess.run(
        cmd,
        capture_output=True, text=True, timeout=timeout,
        creationflags=_CREATE_FLAGS,
    )


def is_docker_installed() -> bool:
    """Check if Docker CLI is available on PATH."""
    return shutil.which("docker") is not None


def is_docker_running() -> bool:
    """Check if Docker daemon is responsive."""
    try:
        return _run_cmd(["docker", "info"], timeout=10).returncode == 0
    except Exception:
        return False


def get_docker_version() -> Optional[str]:
    """Get Docker version string, or None if unavailable."""
    try:
        result = _run_cmd(["docker", "--version"], timeout=5)
        if result.returncode == 0:
            return result.stdout.strip()
    except Exception:
        pass
    return None


def image_exists(image_tag: str) -> bool:
    """Check if a Docker image is already pulled locally."""
    try:
        return _run_cmd(["docker", "image", "inspect", image_tag]).returncode == 0
    except Exception:
        return False


def get_image_size(image_tag: str) -> Optional[str]:
    """Get human-readable image size."""
    try:
        result = _run_cmd(["docker", "image", "inspect", image_tag, "--format", "{{.Size}}"])
        if result.returncode == 0:
            size_bytes = int(result.stdout.strip())
            if size_bytes > 1_073_741_824:
                return f"{size_bytes / 1_073_741_824:.1f} GB"
            return f"{size_bytes / 1_048_576:.0f} MB"
    except Exception:
        pass
    return None


def pull_image(image_tag: str) -> Tuple[bool, str]:
    """Pull a Docker image. Returns (success, user_friendly_message)."""
    try:
        result = _run_cmd(["docker", "pull", image_tag], timeout=600)
        if result.returncode == 0:
            return True, "Model downloaded successfully!"
        stderr = result.stderr.strip().lower()
        if "not found" in stderr or "manifest unknown" in stderr:
            return False, "This model image was not found in the registry.\nIt may have been removed or the tag is incorrect."
        if "unauthorized" in stderr or "authentication" in stderr:
            return False, "Authentication failed.\nThe image may require special access permissions."
        if "no space left" in stderr:
            return False, "Not enough disk space to download this model.\nFree up some space and try again."
        if "timeout" in stderr or "tls handshake" in stderr:
            return False, "Network error during download.\nPlease check your internet connection and try again."
        return False, f"Download failed:\n{result.stderr.strip()[:200]}"
    except subprocess.TimeoutExpired:
        return False, "Download timed out.\nThe model may be very large. Please check your internet speed and try again."
    except FileNotFoundError:
        return False, "Docker command not found.\nPlease ensure Docker Desktop is installed and running."
    except Exception as e:
        return False, f"Unexpected error during download:\n{str(e)[:150]}"


def get_image_version(image_tag: str) -> Optional[str]:
    """Get the image ID to check for updates."""
    try:
        result = _run_cmd(["docker", "image", "inspect", image_tag, "--format", "{{.Id}}"])
        if result.returncode == 0:
            return result.stdout.strip()
    except Exception:
        pass
    return None


def _stop_container(name: str):
    """Stop and remove a container by name (ignore errors)."""
    try:
        _run_cmd(["docker", "rm", "-f", name], timeout=15)
    except Exception:
        pass


def run_model_container(
    image_tag: str,
    container_name: str,
    input_text: Optional[str] = None,
    input_file_path: Optional[str] = None,
    output_dir: Optional[str] = None,
) -> Tuple[bool, str]:
    """
    Run a model in a Docker container.
    Supports text input (via env var) and file input (via volume mount).
    Returns (success, output_text_or_friendly_error).
    """
    # Clean up any previous run
    _stop_container(container_name)

    cmd = ["docker", "run", "--name", container_name, "--rm"]

    # Pass input text as environment variable
    if input_text:
        cmd.extend(["-e", f"INPUT_TEXT={input_text}"])

    # Mount input file if provided
    if input_file_path and os.path.isfile(input_file_path):
        abs_path = os.path.abspath(input_file_path)
        basename = os.path.basename(input_file_path)
        cmd.extend(["-v", f"{abs_path}:/app/input/{basename}"])
        cmd.extend(["-e", f"INPUT_FILE=/app/input/{basename}"])

    # Mount output directory
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        abs_out = os.path.abspath(output_dir)
        cmd.extend(["-v", f"{abs_out}:/app/output"])

    cmd.append(image_tag)

    try:
        result = _run_cmd(cmd, timeout=300)
        if result.returncode == 0:
            output = result.stdout.strip()
            if output:
                return True, output
            # Check if output files were generated
            if output_dir and os.listdir(output_dir):
                files = os.listdir(output_dir)
                return True, f"Model completed successfully!\n\nGenerated {len(files)} output file(s):\n" + "\n".join(f"  • {f}" for f in files[:10])
            return True, "Model completed successfully."
        else:
            stderr = result.stderr.strip()
            if "oom" in stderr.lower() or "memory" in stderr.lower():
                return False, "The model ran out of memory.\nTry closing other applications or allocating more memory to Docker."
            if "no such image" in stderr.lower():
                return False, "Model image not found locally.\nPlease download the model first."
            if "gpu" in stderr.lower() or "nvidia" in stderr.lower() or "cuda" in stderr.lower():
                return False, "This model requires a GPU but none was detected.\nEnsure you have NVIDIA drivers and Docker GPU support configured."
            return False, f"Model execution failed:\n{stderr[:300]}" if stderr else "Model execution failed with no output."

    except subprocess.TimeoutExpired:
        _stop_container(container_name)
        return False, "Model execution timed out (5 minute limit).\nThe input may be too large or the model needs more time."
    except FileNotFoundError:
        return False, "Docker command not found.\nPlease ensure Docker Desktop is installed and running."
    except Exception as e:
        return False, f"Failed to run the model:\n{str(e)[:200]}"


def remove_image(image_tag: str) -> Tuple[bool, str]:
    """Remove a Docker image. Returns (success, message)."""
    try:
        result = _run_cmd(["docker", "rmi", image_tag], timeout=30)
        if result.returncode == 0:
            return True, "Model removed successfully."
        stderr = result.stderr.strip()
        if "being used" in stderr.lower() or "container" in stderr.lower():
            return False, "Cannot remove — a container is still using this image.\nStop all running instances first."
        return False, f"Failed to remove: {stderr[:150]}"
    except Exception as e:
        return False, f"Error removing image: {str(e)[:100]}"


def is_container_running(container_name: str) -> bool:
    """Check if a specific container is currently running."""
    try:
        result = _run_cmd(["docker", "inspect", "-f", "{{.State.Running}}", container_name], timeout=5)
        return result.returncode == 0 and "true" in result.stdout.strip().lower()
    except Exception:
        return False
