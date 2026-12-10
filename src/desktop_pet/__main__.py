import os
import sys

from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import QApplication

from .config import SAMPLE_PET
from .pet import Pet


def main():
    """Usage: desktop-pet [GIF or pet pack folder]. Without a path: the last pet, else the bundled sample."""
    if sys.platform.startswith("linux"):
        # Wayland won't let apps stay on top or move themselves; XWayland does
        os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
    app = QApplication(sys.argv)
    # Tool windows don't count as open, so closing a file dialog would otherwise quit the app
    app.setQuitOnLastWindowClosed(False)
    settings = QSettings("pet", "pet")
    saved = settings.value("gif", "")
    if len(sys.argv) > 1:
        path = sys.argv[1]
    elif saved and os.path.exists(saved):
        path = saved
    else:
        path = SAMPLE_PET
    pet = Pet(settings)
    if not pet.load(path):
        sys.exit(f"Cannot load pet: {path} (need a GIF, or a folder with idle.gif)")
    pet.show()
    pet.ticker.start()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
