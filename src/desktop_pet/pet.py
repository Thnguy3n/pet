import os
import random

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QImageReader, QTransform
from PyQt6.QtWidgets import QApplication, QLabel, QMenu

from .assets import load_movies, pick_gif, pick_pack
from .bubble import Bubble
from .config import (BUBBLE_MS, DRAG_THRESHOLD, FALL_TICK_MS, GRAVITY, GREETINGS, MAX_SCALE,
                     MIN_SCALE, POMODORO_MS, REMINDER_MS, REMINDERS, SCALE_STEP, TICK_MS, WALK_SPEED,
                     WINDOW_FLAGS)


def checkable(action, checked):
    action.setCheckable(True)
    action.setChecked(checked)


class Pet(QLabel):
    def __init__(self, settings):
        super().__init__()
        self.setWindowFlags(WINDOW_FLAGS)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.settings = settings
        self.bubble = Bubble()
        self.movies, self.movie, self.state = {}, None, ""
        self.scale, self.facing = 1.0, 1
        self.mode, self.gravity = "stay", False
        self.vy = self.fy = 0.0
        self.dragging, self.press_pos, self.drag_offset = False, None, None
        self.reacting = QTimer(self, singleShot=True, interval=BUBBLE_MS)  # click animation lasts as long as its bubble
        self.ticker = QTimer(self, interval=TICK_MS, timeout=self.tick, timerType=Qt.TimerType.PreciseTimer)
        self.reminders = QTimer(self, interval=REMINDER_MS,
                                timeout=lambda: self.say(random.choice(REMINDERS), 10000))
        self.pomodoro = QTimer(self, singleShot=True, interval=POMODORO_MS,
                               timeout=lambda: self.say("🍅 Pomodoro done! Take a 5-minute break.", 15000))

    # --- loading & drawing -----------------------------------------------

    def load(self, path):
        """Show a GIF or pet pack and remember it for next launch. Returns False if it can't be loaded."""
        movies = load_movies(path)
        if not movies:
            return False
        for m in movies.values():
            m.frameChanged.connect(lambda _, m=m: m is self.movie and self.show_frame())
        if self.movie:
            self.movie.stop()
        self.movies, self.movie = movies, None
        self.set_state("idle")
        self.rescale()
        self.settings.setValue("gif", os.path.abspath(path))  # relative paths break from another folder
        return True

    def show_frame(self):
        pix = self.movie.currentPixmap()
        if self.facing < 0:
            pix = pix.transformed(QTransform().scale(-1, 1))
        if pix.size() != self.size():
            g = self.geometry()
            self.setFixedSize(pix.size())
            if self.isVisible():  # keep the pet's feet in place when the frame size changes
                self.move(g.center().x() - pix.width() // 2, g.bottom() - pix.height() + 1)
        self.setPixmap(pix)

    def set_state(self, name):
        """Switch animation; states without their own GIF use idle.gif."""
        self.state = name
        movie = self.movies.get(name) or self.movies["idle"]
        if movie is self.movie:
            return
        if self.movie:
            self.movie.stop()
        self.movie = movie
        movie.start()
        self.show_frame()

    def rescale(self):
        for m in self.movies.values():
            m.setScaledSize(QImageReader(m.fileName()).size() * self.scale)
        self.movie.stop()  # restart so the frame is redrawn at the new size now (one-frame GIFs never redraw)
        self.movie.start()
        self.show_frame()

    def set_scale(self, scale):
        self.scale = min(MAX_SCALE, max(MIN_SCALE, scale))
        self.rescale()

    def say(self, text, ms=BUBBLE_MS):
        self.bubble.say(text, self, ms)

    # --- movement ---------------------------------------------------------

    def tick(self):
        if self.dragging:
            return
        area = self.screen().availableGeometry()
        floor = area.bottom() - self.height() + 1
        if self.gravity and self.y() < floor:
            self.fall(floor)
        else:
            self.walk(area, floor)
        if self.bubble.isVisible():
            self.bubble.follow(self)

    def fall(self, floor):
        if self.vy == 0:  # fall starts: track y as float so small 60 fps steps aren't rounded away
            self.fy = self.y()
            self.ticker.setInterval(FALL_TICK_MS)
        dt = FALL_TICK_MS / 1000
        self.vy += GRAVITY * dt
        self.fy = min(floor, self.fy + self.vy * dt)
        self.move(self.x(), round(self.fy))
        self.set_state("fall")

    def walk(self, area, floor):
        self.vy = 0
        if self.ticker.interval() != TICK_MS:
            self.ticker.setInterval(TICK_MS)
        x, y = self.x(), floor if self.gravity else self.y()
        dx = 0
        if self.mode == "walk":
            if x <= area.left():
                self.facing = 1
            elif x + self.width() > area.right():
                self.facing = -1
            dx = WALK_SPEED * self.facing
        self.move(x + dx, y)
        self.set_state("click" if self.reacting.isActive() else "walk" if dx else "idle")

    # --- menu actions -----------------------------------------------------

    def change_gif(self):
        path = pick_gif()
        if path and not self.load(path):
            self.say("Can't read that GIF.")

    def open_pack(self):
        path = pick_pack()
        if path and not self.load(path):
            self.say("That folder has no idle.gif.")

    def toggle_reminders(self):
        if self.reminders.isActive():
            self.reminders.stop()
            self.say("Reminders off.")
        else:
            self.reminders.start()
            self.say("I'll remind you every 30 minutes!")

    def toggle_pomodoro(self):
        if self.pomodoro.isActive():
            self.pomodoro.stop()
            self.say("Pomodoro stopped.")
        else:
            self.pomodoro.start()
            self.say("🍅 Focus for 25 minutes!")

    def build_menu(self):
        # QAction passes a `checked` arg to its slot: `*_` swallows it, `v=...` binds the loop value
        m = QMenu()
        m.addAction("Change GIF…", self.change_gif)
        m.addAction("Open pet pack…", self.open_pack)
        size = m.addMenu("Size")
        for pct in (25, 50, 75, 100, 150, 200):
            size.addAction(f"{pct}%", lambda *_, v=pct / 100: self.set_scale(v))
        opacity = m.addMenu("Opacity")
        for pct in (100, 75, 50, 25):
            opacity.addAction(f"{pct}%", lambda *_, v=pct / 100: self.setWindowOpacity(v))
        behavior = m.addMenu("Behavior")
        for mode, label in (("stay", "Stay"), ("walk", "Walk around")):
            action = behavior.addAction(label, lambda *_, v=mode: setattr(self, "mode", v))
            checkable(action, self.mode == mode)
        checkable(m.addAction("Gravity", lambda *_: setattr(self, "gravity", not self.gravity)), self.gravity)
        m.addSeparator()
        checkable(m.addAction("Reminders (every 30 min)", self.toggle_reminders), self.reminders.isActive())
        m.addAction("Stop Pomodoro" if self.pomodoro.isActive() else "Start Pomodoro (25 min)",
                    self.toggle_pomodoro)
        m.addSeparator()
        m.addAction("Quit", QApplication.quit)
        return m

    # --- mouse ------------------------------------------------------------

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.RightButton:
            self.build_menu().exec(e.globalPosition().toPoint())
        elif e.button() == Qt.MouseButton.MiddleButton:
            self.change_gif()
        elif e.button() == Qt.MouseButton.LeftButton:
            self.press_pos = e.globalPosition().toPoint()
            self.drag_offset = self.press_pos - self.pos()

    def mouseMoveEvent(self, e):
        if self.press_pos is None:
            return
        pos = e.globalPosition().toPoint()
        if not self.dragging and (pos - self.press_pos).manhattanLength() > DRAG_THRESHOLD:
            self.dragging = True
            self.set_state("drag")
        if self.dragging:
            self.move(pos - self.drag_offset)
            if self.bubble.isVisible():
                self.bubble.follow(self)

    def mouseReleaseEvent(self, e):
        if e.button() != Qt.MouseButton.LeftButton or self.press_pos is None:
            return
        self.press_pos = None
        if self.dragging:
            self.dragging = False
            self.vy = 0
            self.reacting.stop()
            self.set_state("idle")
        else:
            self.set_state("click")
            self.say(random.choice(GREETINGS))
            self.reacting.start()

    def wheelEvent(self, e):
        dy = e.angleDelta().y()
        if dy:
            # 120 = one mouse wheel notch; touchpads send many smaller steps per swipe
            self.set_scale(self.scale * SCALE_STEP ** (dy / 120))
