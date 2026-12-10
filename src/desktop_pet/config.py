import os

from PyQt6.QtCore import Qt

STATES = ("idle", "walk", "drag", "fall", "click")
SAMPLE_PET = os.path.join(os.path.dirname(__file__), "pets", "blob")

TICK_MS = 30           # ~33 fps when standing or walking
FALL_TICK_MS = 16      # ~60 fps while falling so the drop looks smooth
WALK_SPEED = 3         # px per tick
GRAVITY = 1700         # px/s²
MIN_SCALE, MAX_SCALE, SCALE_STEP = 0.2, 5.0, 1.1
DRAG_THRESHOLD = 4     # px the mouse must move before a press counts as a drag

BUBBLE_MS = 4000
REMINDER_MS = 30 * 60 * 1000
POMODORO_MS = 25 * 60 * 1000
GREETINGS = ["Dont stop me now!!"]
REMINDERS = ["💧 Drink some water!", "🧘 Stand up and stretch.",
             "👀 Rest your eyes: look far away for 20 s.", "🌬️ Take a deep breath."]

WINDOW_FLAGS = Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool
