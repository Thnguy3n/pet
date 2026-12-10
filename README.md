# Pet 🐾

A GIF desktop pet that floats on your screen: a transparent, borderless window that always stays on top of other windows. Works with any GIF file.

Runs on **Linux, Windows and macOS** (built with Python + PyQt6).

## Controls

| Action | Result |
|---|---|
| Hold left mouse button and drag | Move the pet |
| Middle click | Switch to another GIF |
| Right click | Close the pet |

## Usage

```
python3 pet.py                # open a dialog to pick a GIF
python3 pet.py path/to.gif    # open a GIF directly
```

If you press Cancel in the GIF picker, the pet will not open.

---

## Linux

### Ubuntu / Debian

**1. Install the library:**

```bash
sudo apt install python3-pyqt6
```

Ubuntu blocks `pip install` into the system Python, so install it with `apt`.

**2. Run:**

```bash
QT_QPA_PLATFORM=xcb python3 ~/pet/pet.py
```

> **Why `QT_QPA_PLATFORM=xcb`?** On Wayland (the default on recent Ubuntu), apps are not allowed to keep themselves "always on top". This variable runs the pet through XWayland so it stays on top. On X11 you can leave it out.

### Other distros (Fedora, Arch, ...)

Install PyQt6 with your distro's package manager (`sudo dnf install python3-pyqt6`, `sudo pacman -S python-pyqt6`), or use a virtual environment:

```bash
python3 -m venv ~/pet/.venv
~/pet/.venv/bin/pip install PyQt6
QT_QPA_PLATFORM=xcb ~/pet/.venv/bin/python ~/pet/pet.py
```

### Launch from the app menu (no command needed)

Create the file `~/.local/share/applications/pet.desktop`. Replace `/home/YOUR_NAME` with your home folder, because this file does not understand `~`:

```ini
[Desktop Entry]
Type=Application
Name=Pet
Comment=GIF desktop pet floating on your screen
Exec=env QT_QPA_PLATFORM=xcb python3 /home/YOUR_NAME/pet/pet.py
Icon=face-smile
Terminal=false
Categories=Utility;
```

Then press the **Super** key, type **Pet** and press Enter.

### Start on login

Copy the `pet.desktop` file above into `~/.config/autostart/`. If you don't want to pick a GIF every time, add the GIF path to the end of the `Exec=` line.

---

## Windows

**1. Install Python** from [python.org](https://www.python.org/downloads/). During setup, tick **"Add python.exe to PATH"**.

**2. Install PyQt6:** open Command Prompt and run:

```
pip install PyQt6
```

**3. Run:**

```
pythonw C:\pet\pet.py
```

Use `pythonw` instead of `python` so no black console window appears. Or rename the file to `pet.pyw` and double-click it.

### Start on login

1. Press `Win + R`, type `shell:startup` and press Enter.
2. Create a shortcut to `pet.pyw` (or `pet.exe`) in the folder that opens.

### Package as `pet.exe` (for people without Python)

These commands must run **on Windows**; you cannot build an `.exe` from Linux or macOS:

```
pip install pyinstaller
pyinstaller --onefile --windowed pet.py
```

The result is `dist\pet.exe`, about 30–50 MB because it bundles Qt.

---

## macOS

**1. Install Python 3** from [python.org](https://www.python.org/downloads/) or with `brew install python`.

**2. Install PyQt6 in a virtual environment:**

```bash
python3 -m venv ~/pet/.venv
~/pet/.venv/bin/pip install PyQt6
```

**3. Run:**

```bash
~/pet/.venv/bin/python ~/pet/pet.py
```

---

## Make your own GIF from a video

Requires [ffmpeg](https://ffmpeg.org/) (Ubuntu: `sudo apt install ffmpeg`). This command cuts 3 seconds starting at second 5, at 15 frames per second and 200px wide:

```bash
ffmpeg -ss 5 -t 3 -i video.mp4 -vf "fps=15,scale=200:-1" pet.gif
```

To make the pet look like it "floats" on the screen, remove the GIF background on [ezgif.com](https://ezgif.com/) (*Effects → Replace color with transparency*).

The pet shows the GIF at its original size. For a smaller pet, lower the `200` in the command above.

## Troubleshooting

| Problem | Cause / fix |
|---|---|
| The command runs but no pet appears | Wrong GIF path. Run `pet.py` without a path and pick the GIF in the dialog |
| The pet doesn't stay on top (Linux) | `QT_QPA_PLATFORM=xcb` is missing when running on Wayland |
| Can't switch GIFs | Your mouse or touchpad has no middle button. Close the pet and open it again to pick another GIF |
| The GIF picker doesn't show up | It may be behind another window. Minimize your windows to find it |
| Jagged GIF edges | GIF transparency is all-or-nothing. Use a GIF with a cleanly removed background |
