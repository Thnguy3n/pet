"""Run with: python3 -m unittest discover tests"""
import os
import sys
import tempfile
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")  # no display needed

from PyQt6.QtCore import QEvent, QPoint, QPointF, QSettings, Qt  # noqa: E402
from PyQt6.QtGui import QMouseEvent, QWheelEvent  # noqa: E402
from PyQt6.QtWidgets import QApplication  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from desktop_pet import config  # noqa: E402
from desktop_pet.__main__ import load_start_pet  # noqa: E402
from desktop_pet.pet import Pet  # noqa: E402

FIXTURES = os.path.join(os.path.dirname(__file__), "fixtures")
PACK = os.path.join(FIXTURES, "pack")
IDLE = os.path.join(PACK, "idle.gif")  # 64x64, 3 frames
WALK = os.path.join(PACK, "walk.gif")  # 80x64, 1 frame

app = QApplication.instance() or QApplication([])
app.setQuitOnLastWindowClosed(False)


def mouse(kind, button, pos, buttons=None):
    held = button if buttons is None else buttons
    return QMouseEvent(kind, QPointF(1, 1), QPointF(pos), button, held, Qt.KeyboardModifier.NoModifier)


class PetTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.settings = QSettings(os.path.join(self.tmp.name, "pet.ini"), QSettings.Format.IniFormat)
        self.pet = Pet(self.settings)
        self.assertTrue(self.pet.load(PACK))
        self.pet.show()
        self.area = self.pet.screen().availableGeometry()

    def tearDown(self):
        self.pet.bubble.close()
        self.pet.close()
        self.tmp.cleanup()

    def menu_action(self, *path):
        menu = self.root_menu = self.pet.build_menu()  # keep the root alive: it owns the submenus
        for name in path[:-1]:
            menu = next(a.menu() for a in menu.actions() if a.text() == name)
        return next(a for a in menu.actions() if a.text() == path[-1])

    # --- loading ----------------------------------------------------------

    def test_single_gif_is_used_for_every_state(self):
        self.assertTrue(self.pet.load(IDLE))
        self.pet.set_state("walk")
        self.assertIs(self.pet.movie, self.pet.movies["idle"])

    def test_pack_uses_state_gifs_and_falls_back_to_idle(self):
        self.pet.set_state("walk")
        self.assertEqual(self.pet.width(), 80)
        self.pet.set_state("drag")  # no drag.gif in the pack
        self.assertIs(self.pet.movie, self.pet.movies["idle"])

    def test_folder_without_idle_gif_is_rejected(self):
        with tempfile.TemporaryDirectory() as empty:
            self.assertFalse(self.pet.load(empty))
        self.assertEqual(set(self.pet.movies), {"idle", "walk"})

    def test_bundled_sample_pet_loads(self):
        self.assertTrue(self.pet.load(config.SAMPLE_PET))
        self.assertEqual(set(self.pet.movies), {"idle", "walk", "fall", "click"})  # drag falls back to idle

    def test_last_pet_is_remembered(self):
        self.pet.load(IDLE)
        self.assertEqual(self.settings.value("gif"), os.path.abspath(IDLE))

    def test_relative_path_is_remembered_as_absolute(self):
        cwd = os.getcwd()
        try:
            os.chdir(PACK)
            self.pet.load("idle.gif")
        finally:
            os.chdir(cwd)
        self.assertEqual(self.settings.value("gif"), os.path.abspath(IDLE))

    def test_start_pet_choice(self):
        self.assertTrue(load_start_pet(self.pet, WALK))  # a given path wins
        self.assertEqual(self.settings.value("gif"), os.path.abspath(WALK))  # Qt paths use / on Windows
        self.assertTrue(load_start_pet(self.pet))  # no path: the last pet
        self.assertEqual(self.settings.value("gif"), os.path.abspath(WALK))
        with tempfile.TemporaryDirectory() as broken:  # last pet exists but has no idle.gif: the sample
            self.settings.setValue("gif", broken)
            self.assertTrue(load_start_pet(self.pet))
        self.assertEqual(self.settings.value("gif"), os.path.abspath(config.SAMPLE_PET))
        self.assertFalse(load_start_pet(self.pet, "missing.gif"))  # a bad given path is an error

    # --- size -------------------------------------------------------------

    def test_touchpad_scroll_scales_like_one_wheel_notch(self):
        pos = QPointF(10, 10)
        for _ in range(10):  # a touchpad swipe: many small steps adding up to one notch (120)
            self.pet.wheelEvent(QWheelEvent(pos, pos, QPoint(), QPoint(0, 12), Qt.MouseButton.NoButton,
                                            Qt.KeyboardModifier.NoModifier, Qt.ScrollPhase.NoScrollPhase, False))
        self.assertAlmostEqual(self.pet.scale, config.SCALE_STEP)

    def test_scale_is_clamped(self):
        self.pet.set_scale(100)
        self.assertEqual(self.pet.scale, config.MAX_SCALE)
        self.pet.set_scale(0)
        self.assertEqual(self.pet.scale, config.MIN_SCALE)

    def test_rescale_keeps_feet_in_place(self):
        bottom = self.pet.geometry().bottom()
        self.pet.set_scale(2)
        self.assertEqual(self.pet.width(), 128)
        self.assertEqual(self.pet.geometry().bottom(), bottom)

    def test_one_frame_gif_rescales_immediately(self):
        self.pet.load(WALK)
        self.pet.set_scale(2)
        self.assertEqual(self.pet.width(), 160)

    # --- movement ---------------------------------------------------------

    def test_walk_turns_around_at_screen_edges(self):
        self.pet.mode = "walk"
        self.pet.move(self.area.right() - self.pet.width(), self.area.top() + 100)
        for _ in range(5):
            self.pet.tick()
        self.assertEqual(self.pet.facing, -1)
        self.pet.move(self.area.left(), self.pet.y())
        self.pet.tick()
        self.assertEqual(self.pet.facing, 1)
        self.assertEqual(self.pet.state, "walk")

    def test_pet_is_mirrored_when_facing_left(self):
        self.pet.load(config.SAMPLE_PET)  # asymmetric face, so a mirrored frame differs
        right = self.pet.pixmap().toImage()
        self.pet.facing = -1
        self.pet.show_frame()
        self.assertEqual(self.pet.pixmap().toImage(), right.mirrored(True, False))

    def test_gravity_falls_to_floor_at_60_fps(self):
        self.pet.gravity = True
        self.pet.move(self.area.left() + 100, self.area.top())
        self.pet.tick()
        self.assertEqual(self.pet.state, "fall")
        self.assertEqual(self.pet.ticker.interval(), config.FALL_TICK_MS)
        for _ in range(500):
            if self.pet.state != "fall":
                break
            self.pet.tick()
        self.assertEqual(self.pet.geometry().bottom(), self.area.bottom())
        self.assertEqual(self.pet.ticker.interval(), config.TICK_MS)

    # --- mouse ------------------------------------------------------------

    def test_drag_moves_pet(self):
        start = self.pet.pos() + QPoint(10, 10)
        before = self.pet.pos()
        self.pet.mousePressEvent(mouse(QEvent.Type.MouseButtonPress, Qt.MouseButton.LeftButton, start))
        self.pet.mouseMoveEvent(mouse(QEvent.Type.MouseMove, Qt.MouseButton.NoButton, start + QPoint(50, 20),
                                      Qt.MouseButton.LeftButton))
        self.assertEqual(self.pet.state, "drag")
        self.assertEqual(self.pet.pos(), before + QPoint(50, 20))
        self.pet.mouseReleaseEvent(mouse(QEvent.Type.MouseButtonRelease, Qt.MouseButton.LeftButton, start))
        self.assertFalse(self.pet.dragging)
        self.assertEqual(self.pet.state, "idle")

    def test_click_reacts_with_bubble(self):
        pos = self.pet.pos() + QPoint(10, 10)
        self.pet.mousePressEvent(mouse(QEvent.Type.MouseButtonPress, Qt.MouseButton.LeftButton, pos))
        self.pet.mouseReleaseEvent(mouse(QEvent.Type.MouseButtonRelease, Qt.MouseButton.LeftButton, pos))
        self.assertEqual(self.pet.state, "click")
        self.assertIn(self.pet.bubble.text(), config.GREETINGS)
        self.assertTrue(self.pet.bubble.isVisible())

    def test_click_keeps_walking(self):
        self.pet.mode = "walk"
        self.pet.move(self.area.left() + 200, self.area.top() + 100)
        pos = self.pet.pos() + QPoint(10, 10)
        self.pet.mousePressEvent(mouse(QEvent.Type.MouseButtonPress, Qt.MouseButton.LeftButton, pos))
        self.pet.mouseReleaseEvent(mouse(QEvent.Type.MouseButtonRelease, Qt.MouseButton.LeftButton, pos))
        x = self.pet.x()
        self.pet.tick()
        self.assertEqual(self.pet.x(), x + config.WALK_SPEED)
        self.assertEqual(self.pet.state, "click")
        self.pet.reacting.stop()  # click animation over
        self.pet.tick()
        self.assertEqual(self.pet.state, "walk")

    # --- menu -------------------------------------------------------------

    def test_menu_sets_behavior_size_and_timers(self):
        self.menu_action("Behavior", "Walk around").trigger()
        self.assertEqual(self.pet.mode, "walk")
        self.menu_action("Gravity").trigger()
        self.assertTrue(self.pet.gravity)
        self.menu_action("Size", "200%").trigger()
        self.assertEqual(self.pet.scale, 2.0)
        self.menu_action("Start Pomodoro (25 min)").trigger()
        self.assertTrue(self.pet.pomodoro.isActive())
        self.assertTrue(self.menu_action("Stop Pomodoro"))
        self.menu_action("Reminders (every 30 min)").trigger()
        self.assertTrue(self.pet.reminders.isActive())


if __name__ == "__main__":
    unittest.main()
