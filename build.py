#!/usr/bin/env python3
"""Build script to create a standalone executable of the Galaga Clone game."""
import os
import sys
import subprocess
import shutil


def check_pyinstaller():
    """Check if PyInstaller is installed, install if not."""
    try:
        import PyInstaller
        print(f"PyInstaller {PyInstaller.__version__} found.")
        return True
    except ImportError:
        print("PyInstaller not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("PyInstaller installed successfully.")
        return True


def get_project_root():
    """Get the project root directory."""
    return os.path.dirname(os.path.abspath(__file__))


def build_executable():
    """Build the standalone executable."""
    project_root = get_project_root()

    # Paths
    main_script = os.path.join(project_root, "main.py")
    assets_dir = os.path.join(project_root, "assets")
    dist_dir = os.path.join(project_root, "dist")
    build_dir = os.path.join(project_root, "build")

    # Clean previous builds
    for dir_path in [dist_dir, build_dir]:
        if os.path.exists(dir_path):
            print(f"Cleaning {dir_path}...")
            shutil.rmtree(dir_path)

    # Build PyInstaller command
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",                          # Single executable
        "--windowed",                         # No console window (GUI app)
        "--name", "GalagaClone",              # Executable name
        f"--add-data={assets_dir};assets",    # Bundle assets (Windows uses ;)
        "--clean",                            # Clean cache before building
        "--noconfirm",                        # Replace output without asking
    ]

    # Add icon if exists
    icon_path = os.path.join(assets_dir, "icon.ico")
    if os.path.exists(icon_path):
        cmd.append(f"--icon={icon_path}")

    # Add hidden imports for pygame
    cmd.extend([
        "--hidden-import=pygame",
        "--hidden-import=numpy",
    ])

    # Add the main script
    cmd.append(main_script)

    print("Building executable with command:")
    print(" ".join(cmd))
    print()

    # Run PyInstaller
    try:
        subprocess.check_call(cmd, cwd=project_root)

        # Success message
        exe_path = os.path.join(dist_dir, "GalagaClone.exe")
        if os.path.exists(exe_path):
            print()
            print("=" * 60)
            print("BUILD SUCCESSFUL!")
            print("=" * 60)
            print(f"Executable created at: {exe_path}")
            print(f"File size: {os.path.getsize(exe_path) / (1024*1024):.2f} MB")
            print()
            print("You can now distribute GalagaClone.exe as a standalone game.")
        else:
            print("Build completed but executable not found at expected location.")

    except subprocess.CalledProcessError as e:
        print(f"Build failed with error code {e.returncode}")
        sys.exit(1)


def main():
    """Main entry point."""
    print("=" * 60)
    print("Galaga Clone - Build Script")
    print("=" * 60)
    print()

    # Check/install PyInstaller
    if not check_pyinstaller():
        print("Failed to install PyInstaller.")
        sys.exit(1)

    print()

    # Build the executable
    build_executable()


if __name__ == "__main__":
    main()
