# Pet 🐾

A GIF desktop pet that floats on your screen: a transparent, borderless window that always stays on top of other windows. It walks, falls, reacts when you poke it, and can remind you to take breaks. Use one of the bundled pets, **Blob** or **Pepe**, or any GIF you like.

![Blob falling, walking, being clicked and dragged](docs/demo.gif)

![Pepe falling, typing, running, swinging an axe when poked, and being dragged](docs/demo-pepe.gif)

Runs on **Linux, Windows and macOS** (built with Python + PyQt6).

## Download

Ready-to-run apps (no Python needed) are on the [Releases page](https://github.com/Thnguy3n/pet/releases/latest):

| OS | File | How to run |
|---|---|---|
| Windows | `desktop-pet-windows.exe` | Double-click. If SmartScreen warns, click *More info → Run anyway* |
| macOS | `desktop-pet-macos.zip` | Unzip, then right-click `desktop-pet.app` → *Open* the first time |
| Linux | `desktop-pet-linux.tar.gz` | `tar -xzf desktop-pet-linux.tar.gz && ./desktop-pet` |

The apps are not code-signed, which is why Windows and macOS ask for confirmation the first time.

## Controls

| Action | Result |
|---|---|
| Hold left mouse button and drag | Move the pet |
| Left click | Poke the pet: it reacts and says something, and keeps walking if it was walking |
| Scroll wheel | Make the pet bigger / smaller |
| Right click | Menu (see below) |
| Middle click | Switch to another GIF (shortcut) |

### Right-click menu

| Item | What it does |
|---|---|
| Change GIF… | Pick another GIF |
| Open pet pack… | Pick a pet pack folder (see below) |
| Size / Opacity | Preset sizes (50–200%) and transparency |
| Behavior → Stay | The pet stays where you put it |
| Behavior → Walk around | The pet walks left and right, turning around at the screen edges |
| Gravity | The pet falls down and walks on the bottom of the screen |
| Reminders (every 30 min) | Speech bubble reminders: drink water, stretch, rest your eyes |
| Start Pomodoro (25 min) | A 25-minute focus timer; the pet tells you when to take a break |
| Quit | Close the pet |

## Usage

```
desktop-pet                 # open the last pet you used (Blob the first time)
desktop-pet path/to.gif     # open a GIF
desktop-pet path/to/folder  # open a pet pack
```

From a source checkout, use `python3 pet.py` instead of `desktop-pet`, with the same arguments.

## Pet packs

A single GIF is used for everything. For a livelier pet, put several GIFs in one folder and open it with *Right click → Open pet pack…*:

| File | When it plays |
|---|---|
| `idle.gif` | **Required.** Standing still |
| `walk.gif` | Walking |
| `drag.gif` | While you drag the pet |
| `fall.gif` | Falling (with Gravity on) |
| `click.gif` | After you click the pet |

Every file except `idle.gif` is optional; missing ones fall back to `idle.gif`. GIFs should **face right**: the pet is mirrored automatically when it moves left.

Bundled pet packs (examples you can copy):

| Pet | Idle | Walk | Click | Fall | Drag |
|---|---|---|---|---|---|
| [Blob](src/desktop_pet/pets/blob) | Breathing, blinking | Hopping | Happy, with a heart | Arms up, surprised | Wobbling, worried |
| [Pepe](src/desktop_pet/pets/pepe) | Typing at a keyboard | Running | Swinging an axe | Tumbling | (uses idle) |

Blob opens by default. To open Pepe from a source checkout:

```bash
python3 pet.py src/desktop_pet/pets/pepe
```

Blob was drawn for this project, so you're free to reuse it. Pepe the Frog is a character created by Matt Furie; the Pepe GIFs are fan-made emotes and are **not** covered by that permission.

---

## Run from source

### Linux (Ubuntu / Debian)

```bash
sudo apt install python3-pyqt6
python3 ~/pet/pet.py
```

Ubuntu blocks `pip install` into the system Python, so install PyQt6 with `apt`. On other distros use `sudo dnf install python3-pyqt6`, `sudo pacman -S python-pyqt6`, or a virtual environment (see macOS below).

> **Wayland note:** On Wayland (the default on recent Ubuntu), apps are not allowed to keep themselves "always on top", so on Linux the pet runs through XWayland (`QT_QPA_PLATFORM=xcb`) automatically.

**Launch from the app menu:** create `~/.local/share/applications/pet.desktop`. Replace `/home/YOUR_NAME` with your home folder, because this file does not understand `~`:

```ini
[Desktop Entry]
Type=Application
Name=Pet
Comment=GIF desktop pet floating on your screen
Exec=python3 /home/YOUR_NAME/pet/pet.py
Icon=face-smile
Terminal=false
Categories=Utility;
```

Then press the **Super** key, type **Pet** and press Enter. To start the pet on login, copy the same file into `~/.config/autostart/`.

### Windows

1. Install Python from [python.org](https://www.python.org/downloads/). During setup, tick **"Add python.exe to PATH"**.
2. In Command Prompt: `pip install PyQt6`
3. Run `pythonw C:\pet\pet.py` (`pythonw` hides the black console window).

To start on login: press `Win + R`, type `shell:startup`, and put a shortcut to `desktop-pet-windows.exe` (or `pet.py`) in the folder that opens.

### macOS

```bash
python3 -m venv ~/pet/.venv
~/pet/.venv/bin/pip install PyQt6
~/pet/.venv/bin/python ~/pet/pet.py
```

### Install as a command

From the project folder, in a virtual environment:

```bash
pip install .
desktop-pet
```

---

## Make your own GIF from a video

Requires [ffmpeg](https://ffmpeg.org/) (Ubuntu: `sudo apt install ffmpeg`). This command cuts 3 seconds starting at second 5, at 15 frames per second and 200px wide:

```bash
ffmpeg -ss 5 -t 3 -i video.mp4 -vf "fps=15,scale=200:-1" pet.gif
```

To make the pet look like it "floats" on the screen, remove the GIF background on [ezgif.com](https://ezgif.com/) (*Effects → Replace color with transparency*).

You can also resize the pet any time with the scroll wheel or *Right click → Size*.

## Troubleshooting

| Problem | Cause / fix |
|---|---|
| `Cannot load pet: ...` | Wrong path, broken GIF, or a pet pack folder without `idle.gif` |
| The pet doesn't stay on top (Linux) | Something set `QT_QPA_PLATFORM=wayland`. Unset it so the pet can use XWayland |
| No middle button on touchpad | Use *Right click → Change GIF…* instead |
| The GIF picker doesn't show up | It may be behind another window. Minimize your windows to find it |
| Jagged GIF edges | GIF transparency is all-or-nothing. Use a GIF with a cleanly removed background |

## Development

```
pet.py                  # runs the app from a source checkout
src/desktop_pet/
  __main__.py           # main(): picks which pet to open and starts the app
  pet.py                # Pet window: animation, movement, mouse, menu
  bubble.py             # speech bubble
  assets.py             # loading GIFs / pet packs, file pickers
  config.py             # tunable constants (speeds, timers, messages)
  pets/blob/            # bundled sample pets
  pets/pepe/
tests/                  # unit tests (no display needed)
.github/workflows/      # CI tests and release builds
```

Run the tests:

```bash
python3 -m unittest discover tests
```

Every push runs the tests on Linux, Windows and macOS. To publish a release, bump `__version__` in `src/desktop_pet/__init__.py`, then push a tag; GitHub Actions builds the three apps and attaches them to a new Release:

```bash
git tag v0.1.0 && git push origin v0.1.0
```

To build an app locally (on the OS you want to build for):

```bash
pip install . pyinstaller
pyinstaller --windowed --onefile --name desktop-pet --collect-data desktop_pet pet.py
```
