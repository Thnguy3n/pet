import os
import sys

from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import QApplication

from .config import SAMPLE_PET
from .pet import Pet


def load_start_pet(pet, path=None):
    """Open the given path; without one, the last pet, or the bundled sample if that is gone or broken."""
    if path:
        return pet.load(path)
    return pet.load(pet.settings.value("gif", "")) or pet.load(SAMPLE_PET)


def main():
    """Usage: desktop-pet [GIF or pet pack folder]. Without a path: the last pet, else the bundled sample."""
    if sys.platform.startswith("linux"):
        # Wayland won't let apps stay on top or move themselves; XWayland does
        os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
    app = QApplication(sys.argv)
    # Tool windows don't count as open, so closing a file dialog would otherwise quit the app
    app.setQuitOnLastWindowClosed(False)
    path = sys.argv[1] if len(sys.argv) > 1 else None
    pet = Pet(QSettings("pet", "pet"))
    if not load_start_pet(pet, path):
        sys.exit(f"Cannot load pet: {path or SAMPLE_PET} (need a GIF, or a folder with idle.gif)")
    pet.show()
    pet.ticker.start()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
