import sys
from PyQt6.QtWidgets import QApplication, QLabel, QFileDialog
from PyQt6.QtGui import QMovie
from PyQt6.QtCore import Qt

app = QApplication(sys.argv)
app.setQuitOnLastWindowClosed(False)  

def pick():
    return QFileDialog.getOpenFileName(None, "select GIF", "", "GIF (*.gif)")[0]

path = sys.argv[1] if len(sys.argv) > 1 else pick()
if not path:
    sys.exit()

w = QLabel()
w.setWindowFlags(Qt.WindowType.FramelessWindowHint
                 | Qt.WindowType.WindowStaysOnTopHint
                 | Qt.WindowType.Tool)
w.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

movie = QMovie(path)
w.setMovie(movie)
movie.start()
w.adjustSize()

def press(e):
    if e.button() == Qt.MouseButton.RightButton:
        app.quit()
    elif e.button() == Qt.MouseButton.MiddleButton:
        p = pick()
        if p:
            movie.stop()
            movie.setFileName(p)
            movie.start()
            w.adjustSize()
    else:
        w.windowHandle().startSystemMove()

w.mousePressEvent = press
w.show()
sys.exit(app.exec())
