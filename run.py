"""Create the local environment and launch the wallet API with one command."""

import os
import subprocess
import sys
from pathlib import Path


def virtual_environment_python(venv_directory: Path) -> Path:
    """Resolve the platform-specific Python executable inside a virtualenv.

    Args:
        venv_directory: Root directory of the virtual environment.

    Returns:
        Path to the environment's Python executable.
    """
    if os.name == "nt":
        return venv_directory / "Scripts" / "python.exe"
    return venv_directory / "bin" / "python"


def main() -> None:
    """Prepare project dependencies and start the development API server."""
    project_root = Path(__file__).resolve().parent
    venv_directory = project_root / ".venv"
    venv_python = virtual_environment_python(venv_directory)

    if not venv_python.exists():
        subprocess.run(
            [sys.executable, "-m", "venv", str(venv_directory)],
            cwd=project_root,
            check=True,
        )

    subprocess.run(
        [
            str(venv_python),
            "-m",
            "pip",
            "install",
            "--disable-pip-version-check",
            "-e",
            str(project_root),
        ],
        cwd=project_root,
        check=True,
    )
    subprocess.run(
        [
            str(venv_python),
            "-m",
            "uvicorn",
            "wallet_api.main:app",
            "--app-dir",
            str(project_root / "src"),
            "--no-access-log",
            "--reload",
        ],
        cwd=project_root,
        check=True,
    )


if __name__ == "__main__":
    main()

