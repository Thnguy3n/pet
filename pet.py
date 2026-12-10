"""Run the pet from a source checkout: python3 pet.py [GIF or pet pack folder]"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from desktop_pet.__main__ import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
