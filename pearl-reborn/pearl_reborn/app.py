import sys, json
from pathlib import Path
from PySide6.QtCore import QObject, Signal, Qt
try:
    from pynput import keyboard
except ImportError:
    keyboard = None
from PySide6.QtGui import QPixmap, QImage
from PySide6.QtWidgets import (QApplication,QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,QSpinBox,QComboBox,QGroupBox,QMessageBox,QTabWidget,QListWidget,QFileDialog,QLineEdit,QDoubleSpinBox,QTextEdit)
from .engine import MacroEngine, Action
from .recorder import MouseRecorder
from .capture import capture_primary_monitor
from .vision import match_template, read_screen_text
from .license import LicenseManager
from .config import load_settings, save_settings

class Bus(QObject):
    status=Signal(str); action=Signal(object); hotkey=Signal(str)
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__(); self.setWindowTitle("Pearl Reborn — independent macro studio"); self.resize(850,700)
        if not LicenseManager().is_authorized(): raise SystemExit(1)
        self.bus=Bus(); self.bus.status.connect(self.set_status); self.bus.action.connect(self.add_action); self.bus.hotkey.connect(self.handle_hotkey)
        self.engine=MacroEngine(self.bus.status.emit); self.recorder=MouseRecorder(self.bus.action.emit,self.bus.status.emit); self.actions=[]; self.settings=load_settings(); self.hotkey_listener=None
        if keyboard is not None:
            self.hotkey_listener=keyboard.Listener(on_press=self._on_hotkey); self.hotkey_listener.start()
        tabs=QTabWidget(); tabs.addTab(self.macro_tab(),"Macro studio"); tabs.addTab(self.vision_tab(),"Visual detection"); tabs.addTab(self.audit_tab(),"Package audit")
        base=QWidget(); lay=QVBoxLayout(base); lay.addWidget(QLabel("PEARL REBORN  |  independent open-source project")); lay.addWidget(tabs); self.status=QLabel("Ready"); lay.addWidget(self.status); self.setCentralWidget(base)
    def set_status(self,s): self.status.setText(s)
    def _on_hotkey(self, key):
        try:
            if key == keyboard.Key.f6: self.bus.hotkey.emit("record")
            elif key == keyboard.Key.f7: self.bus.hotkey.emit("stop")
        except Exception: pass
    def handle_hotkey(self, action):
        if action == "record": self.toggle_record()
        elif action == "stop":
            self.engine.stop()
            if self.recorder.active: self.toggle_record()
    def macro_tab(self):
        w=QWidget(); l=QVBoxLayout(w); box=QGroupBox("Record and replay mouse macros"); b=QVBoxLayout(box)
        row=QHBoxLayout(); self.rec=QPushButton("Start recording"); self.rec.clicked.connect(self.toggle_record); clear=QPushButton("Clear actions"); clear.clicked.connect(self.clear_actions); row.addWidget(self.rec); row.addWidget(clear); b.addLayout(row)
        self.action_list=QListWidget(); b.addWidget(self.action_list)
        opts=QHBoxLayout(); self.repeat=QSpinBox(); self.repeat.setRange(0,100000); self.repeat.setValue(1); opts.addWidget(QLabel("Repeats (0 = infinite)")); opts.addWidget(self.repeat); b.addLayout(opts)
        row=QHBoxLayout(); play=QPushButton("Play"); play.clicked.connect(self.play); stop=QPushButton("Stop"); stop.clicked.connect(self.engine.stop); row.addWidget(play); row.addWidget(stop); b.addLayout(row)
        manual=QGroupBox("Add a click"); m=QHBoxLayout(manual); self.mx=QSpinBox(); self.mx.setRange(0,30000); self.mx.setValue(500); self.my=QSpinBox(); self.my.setRange(0,30000); self.my.setValue(500); add=QPushButton("Add click"); add.clicked.connect(lambda:self.add_action(Action("click",self.mx.value(),self.my.value(),"left",0.1))); m.addWidget(QLabel("X")); m.addWidget(self.mx); m.addWidget(QLabel("Y")); m.addWidget(self.my); m.addWidget(add)
        row=QHBoxLayout(); save=QPushButton("Save macro…"); save.clicked.connect(self.save_macro); load=QPushButton("Load macro…"); load.clicked.connect(self.load_macro); row.addWidget(save); row.addWidget(load)
        l.addWidget(box); l.addWidget(manual); l.addLayout(row); l.addStretch(); return w
    def toggle_record(self):
        if self.recorder.active: self.recorder.stop(); self.rec.setText("Start recording")
        else: self.recorder.start(); self.rec.setText("Stop recording")
    def add_action(self,a): self.actions.append(a); self.action_list.addItem(f"{len(self.actions):03}  {a.kind}  ({a.x}, {a.y})  wait {a.delay:.3f}s")
    def clear_actions(self): self.engine.stop(); self.actions.clear(); self.action_list.clear()
    def play(self): self.engine.start(self.actions,self.repeat.value())
    def save_macro(self):
        p,_=QFileDialog.getSaveFileName(self,"Save macro","macro.json","Pearl macro (*.json)")
        if p: Path(p).write_text(json.dumps([a.__dict__ for a in self.actions],indent=2),encoding="utf8")
    def load_macro(self):
        p,_=QFileDialog.getOpenFileName(self,"Load macro","","Pearl macro (*.json)")
        if p:
            try:
                self.clear_actions()
                for item in json.loads(Path(p).read_text(encoding="utf8")): self.add_action(Action(**item))
            except Exception as e: QMessageBox.warning(self,"Load failed",str(e))
    def vision_tab(self):
        w=QWidget(); l=QVBoxLayout(w); self.preview=QLabel("Capture preview"); self.preview.setAlignment(Qt.AlignCenter); self.preview.setMinimumHeight(260); l.addWidget(self.preview)
        row=QHBoxLayout(); cap=QPushButton("Capture screen"); cap.clicked.connect(self.capture); template=QPushButton("Choose template and find it"); template.clicked.connect(self.find_template); row.addWidget(cap); row.addWidget(template); l.addLayout(row)
        self.threshold=QDoubleSpinBox(); self.threshold.setRange(0.1,0.999); self.threshold.setSingleStep(.01); self.threshold.setValue(.88); l.addWidget(QLabel("Template match confidence")); l.addWidget(self.threshold)
        ocr=QPushButton("Read visible text (optional Tesseract)"); ocr.clicked.connect(self.ocr); l.addWidget(ocr); self.vision_out=QTextEdit(); self.vision_out.setReadOnly(True); l.addWidget(self.vision_out); return w
    def capture(self):
        try:
            im=capture_primary_monitor().convert("RGB"); q=QImage(im.tobytes(),im.width,im.height,im.width*3,QImage.Format_RGB888).copy(); self.preview.setPixmap(QPixmap.fromImage(q).scaled(self.preview.size(),Qt.KeepAspectRatio,Qt.SmoothTransformation)); self.set_status(f"Captured {im.width} × {im.height}")
        except Exception as e: self.set_status(str(e))
    def find_template(self):
        p,_=QFileDialog.getOpenFileName(self,"Select reference image","","Images (*.png *.jpg *.jpeg *.bmp)")
        if not p:return
        try:
            r=match_template(p,self.threshold.value()); self.vision_out.setPlainText(json.dumps(r,indent=2)); self.set_status("Template found" if r["found"] else "No confident match")
            if r["found"]: self.add_action(Action("click",*r["center"],"left",0.1))
        except Exception as e: QMessageBox.warning(self,"Detection failed",str(e))
    def ocr(self):
        try:self.vision_out.setPlainText(read_screen_text())
        except Exception as e: QMessageBox.information(self,"OCR unavailable",str(e))
    def audit_tab(self):
        w=QWidget(); l=QVBoxLayout(w); l.addWidget(QLabel("Inventory and printable-string scan. This does not decrypt, patch, or bypass authentication.")); b=QPushButton("Choose Pearl ZIP and create audit report"); b.clicked.connect(self.run_audit); l.addWidget(b); self.audit_out=QTextEdit(); self.audit_out.setReadOnly(True); l.addWidget(self.audit_out); return w
    def run_audit(self):
        p,_=QFileDialog.getOpenFileName(self,"Select original package","","ZIP archives (*.zip)")
        if not p:return
        out,_=QFileDialog.getSaveFileName(self,"Save audit report","pearl-audit.txt","Text (*.txt)")
        if not out:return
        try:
            from .audit import audit
            n=audit(p,out); self.audit_out.setPlainText(f"Scanned {n} archive entries. Report saved to {out}"); self.set_status("Package audit complete")
        except Exception as e: QMessageBox.warning(self,"Audit failed",str(e))
    def closeEvent(self,event):
        self.recorder.stop(); self.engine.stop()
        if self.hotkey_listener:
            self.hotkey_listener.stop()
        try: save_settings(self.settings)
        except Exception: pass
        event.accept()
def main():
    app=QApplication(sys.argv); win=MainWindow(); win.show(); sys.exit(app.exec())
