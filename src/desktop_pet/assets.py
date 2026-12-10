import os

from PyQt6.QtGui import QImageReader, QMovie
from PyQt6.QtWidgets import QFileDialog

from .config import STATES


def pick_gif():
    return QFileDialog.getOpenFileName(None, "Select GIF", "", "GIF (*.gif)")[0]


def pick_pack():
    return QFileDialog.getExistingDirectory(None, "Select pet pack folder")


def load_movies(path):
    """Return {state: QMovie} for a GIF file or a pet pack folder, or None if it has no readable idle GIF."""
    if os.path.isdir(path):
        files = {name: os.path.join(path, f"{name}.gif") for name in STATES}
    else:
        files = {"idle": path}
    movies = {name: QMovie(f) for name, f in files.items() if QImageReader(f).canRead()}
    return movies if "idle" in movies else None
