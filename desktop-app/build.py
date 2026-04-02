"""
Build script — creates a single-file .exe using PyInstaller.
Run: python build.py
Output: dist/AIMarket-Setup.exe
"""

import subprocess
import sys
import os


def build():
    name = "AIMarket-Setup"
    main_script = "main.py"

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--windowed",
        "--name", name,
        "--add-data", f"config.py{os.pathsep}.",
        "--hidden-import", "customtkinter",
        "--hidden-import", "requests",
        "--hidden-import", "PIL",
        "--collect-all", "customtkinter",
        main_script,
    ]

    # Add icon if available
    if os.path.exists("assets/icon.ico"):
        cmd.extend(["--icon", "assets/icon.ico"])

    print(f"Building {name}...")
    print(f"Command: {' '.join(cmd)}")

    result = subprocess.run(cmd, cwd=os.path.dirname(os.path.abspath(__file__)))

    if result.returncode == 0:
        print(f"\n✓ Build successful! Output: dist/{name}.exe")
    else:
        print(f"\n✗ Build failed with code {result.returncode}")
        sys.exit(1)


if __name__ == "__main__":
    build()
