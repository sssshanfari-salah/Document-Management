import os
import shutil
import subprocess
import sys


PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
APP_ENTRY = os.path.join(PROJECT_DIR, "document_management_ui.py")
DIST_DIR = os.path.join(PROJECT_DIR, "dist")
BUILD_DIR = os.path.join(PROJECT_DIR, "build")
SPEC_DIR = os.path.join(PROJECT_DIR, "build")
APP_NAME = "DocumentManagementApp"


def ensure_pyinstaller():
    pyinstaller = shutil.which("pyinstaller")
    if pyinstaller:
        return pyinstaller

    print("PyInstaller was not found in PATH.")
    print("Install it with: python -m pip install pyinstaller")
    raise SystemExit(1)


def build_app():
    if not os.path.exists(APP_ENTRY):
        raise FileNotFoundError(f"Entry script not found: {APP_ENTRY}")

    pyinstaller_path = ensure_pyinstaller()

    command = [
        pyinstaller_path,
        "--name",
        APP_NAME,
        "--onefile",
        "--windowed",
        "--distpath",
        DIST_DIR,
        "--workpath",
        BUILD_DIR,
        "--specpath",
        SPEC_DIR,
        "--hidden-import",
        "registeration",
        "--hidden-import",
        "win32print",
        "--hidden-import",
        "win32api",
        APP_ENTRY,
    ]

    print("Starting package build...")
    print("Command:", " ".join(command))
    subprocess.run(command, check=True)
    print(f"Build completed successfully. Output: {os.path.join(DIST_DIR, APP_NAME + '.exe')}")


if __name__ == "__main__":
    try:
        build_app()
    except KeyboardInterrupt:
        print("\nPackaging cancelled by user.")
        sys.exit(1)
    except Exception as exc:
        print(f"Packaging failed: {exc}")
        sys.exit(1)
