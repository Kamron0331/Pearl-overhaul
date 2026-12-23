"""Threaded, stoppable macro playback for Pearl Reborn."""
import threading
from dataclasses import dataclass, asdict

try:
    import pyautogui
except Exception:
    pyautogui = None

ALLOWED_KINDS = {"click", "move", "scroll"}
ALLOWED_BUTTONS = {"left", "right", "middle"}

@dataclass
class Action:
    kind: str
    x: int = 0
    y: int = 0
    button: str = "left"
    delay: float = 0.0

    def __post_init__(self):
        if self.kind not in ALLOWED_KINDS:
            raise ValueError(f"Unsupported action: {self.kind}")
        self.x, self.y = int(self.x), int(self.y)
        self.delay = float(self.delay)
        if self.delay < 0 or self.delay > 3600:
            raise ValueError("Action delay must be between 0 and 3600 seconds")
        if self.kind == "click" and self.button not in ALLOWED_BUTTONS:
            raise ValueError("Mouse button must be left, right, or middle")

    def to_dict(self):
        return asdict(self)

class MacroEngine:
    def __init__(self, emit=lambda message: None):
        self.stop_event = threading.Event()
        self.thread = None
        self.emit = emit

    @property
    def running(self):
        return self.thread is not None and self.thread.is_alive()

    def start(self, actions, repeat=1):
        if pyautogui is None:
            self.emit("Missing dependency: install pyautogui")
            return
        if self.running:
            self.emit("A macro is already running")
            return
        if not actions:
            self.emit("Add or record actions before playback")
            return
        try:
            safe_actions = [a if isinstance(a, Action) else Action(**a) for a in actions]
        except (TypeError, ValueError) as exc:
            self.emit(f"Invalid macro: {exc}")
            return
        self.stop_event.clear()
        self.thread = threading.Thread(target=self._play, args=(safe_actions, max(0, int(repeat))), daemon=True)
        self.thread.start()

    def _play(self, actions, repeat):
        completed = 0
        self.emit("Playing macro — Stop or F7 to stop")
        try:
            loops = 0
            while not self.stop_event.is_set() and (repeat == 0 or loops < repeat):
                for action in actions:
                    if self.stop_event.is_set():
                        break
                    if action.kind == "click":
                        pyautogui.click(action.x, action.y, button=action.button)
                    elif action.kind == "move":
                        pyautogui.moveTo(action.x, action.y)
                    elif action.kind == "scroll":
                        pyautogui.moveTo(action.x, action.y)
                        pyautogui.scroll(action.y)
                    completed += 1
                    self.stop_event.wait(action.delay)
                loops += 1
        except Exception as exc:
            self.emit(f"Playback error: {exc}")
        finally:
            self.emit(f"Playback ended — {completed} actions executed")

    def stop(self):
        self.stop_event.set()
