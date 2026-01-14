"""Utility for handling resource paths in both development and bundled modes."""
import os
import sys


def get_resource_path(relative_path):
    """Get the absolute path to a resource, works for both dev and PyInstaller bundle.

    Args:
        relative_path: Path relative to the project root (e.g., "assets/player.png")

    Returns:
        Absolute path to the resource
    """
    if getattr(sys, 'frozen', False):
        # Running as a bundled executable (PyInstaller)
        # _MEIPASS is the temp folder where PyInstaller extracts files
        base_path = sys._MEIPASS
    else:
        # Running in development mode
        # Go up from src/ to project root
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    return os.path.join(base_path, relative_path)


def get_assets_path():
    """Get the path to the assets directory."""
    return get_resource_path("assets")
