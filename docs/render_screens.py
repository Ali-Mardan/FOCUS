"""Render the FOCUS windows offscreen with an example plan and save one PNG.

The plan below is a hand-written example, not LLM output. No Ollama call is made.

Usage (from the repo root): pip install PyQt5 psutil, then
    python docs/render_screens.py . docs/screens.png
"""
import os, sys
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QPA_FONTDIR", "C:/Windows/Fonts")
repo, out = sys.argv[1], sys.argv[2]
sys.path.insert(0, repo)
import types
# monitor.py is imported by main.py but never started here; stub the Windows-only modules.
for _m in ('win32gui', 'win32process'):
    sys.modules.setdefault(_m, types.ModuleType(_m))
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QPixmap, QPainter, QColor
from PyQt5.QtCore import Qt

app = QApplication(sys.argv)
import main as focus_main
from overlay import OverlayWindow
from nudge import NudgeDialog

goal = "Write the first draft of my project report"
steps = [
    {"step": "Collect notes and results into one outline", "allowed_apps": ["notion", "notepad"]},
    {"step": "Write the introduction and problem statement", "allowed_apps": ["winword", "docs.google"]},
    {"step": "Write the method and results sections", "allowed_apps": ["winword", "docs.google"]},
    {"step": "Add the charts and tables", "allowed_apps": ["excel", "winword"]},
    {"step": "Read it through once and fix errors", "allowed_apps": ["winword", "docs.google"]},
]

setup = focus_main.SetupScreen()
setup.show()
for child in setup.findChildren(object):
    if child.__class__.__name__ in ("QLineEdit", "QTextEdit", "QPlainTextEdit"):
        try:
            child.setText(goal)
        except AttributeError:
            child.setPlainText(goal)
overlay = OverlayWindow()
overlay.set_plan(goal, steps)
overlay._advance_step()
overlay.show()
overlay.resize(300, 470)  # give the step list its full 220px scroll height
nudge = NudgeDialog("YouTube - Google Chrome", steps[1]["step"])
nudge.show()
app.processEvents()

shots = [w.grab() for w in (setup, overlay, nudge)]
gap = 24
W = sum(s.width() for s in shots) + gap * (len(shots) + 1)
H = max(s.height() for s in shots) + gap * 2
canvas = QPixmap(W, H)
canvas.fill(QColor("#e9ecef"))
p = QPainter(canvas)
x = gap
for s in shots:
    p.drawPixmap(x, gap, s)
    x += s.width() + gap
p.end()
canvas.save(out)
print("saved", out, W, H, [ (s.width(), s.height()) for s in shots])
