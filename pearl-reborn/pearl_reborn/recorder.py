"""Mouse click recorder. Listener callbacks are relayed through Qt signals."""
import time
try:
    from pynput import mouse
except ImportError:
    mouse = None
from .engine import Action

class MouseRecorder:
    def __init__(self, on_action, on_state=lambda message: None):
        self.on_action = on_action
        self.on_state = on_state
        self.listener = None
        self.last = None
        self.active = False

    def start(self):
        if mouse is None:
            self.on_state("Install pynput to record: pip install pynput")
            return
        if self.active:
            return
        self.active = True
        self.last = time.monotonic()
        self.listener = mouse.Listener(on_click=self._click)
        self.listener.start()
        self.on_state("Recording mouse clicks…")

    def _click(self, x, y, button, pressed):
        if not self.active or not pressed:
            return
        now = time.monotonic()
        delay = max(0.0, now - self.last)
        self.last = now
        name = getattr(button, "name", "left")
        if name not in {"left", "right", "middle"}:
            name = "left"
        self.on_action(Action("click", int(x), int(y), name, delay))

    def stop(self):
        self.active = False
        if self.listener:
            self.listener.stop()
            self.listener = None
        self.on_state("Recording stopped")
