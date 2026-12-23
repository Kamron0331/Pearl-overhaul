import json
from pathlib import Path
DEFAULT={"interval_ms":100,"clicks_per_run":1,"button":"left"}
def settings_path(): return Path.home()/".pearl_reborn.json"
def load_settings():
    try: return {**DEFAULT,**json.loads(settings_path().read_text(encoding="utf8"))}
    except Exception:return DEFAULT.copy()
def save_settings(data): settings_path().write_text(json.dumps(data,indent=2),encoding="utf8")
