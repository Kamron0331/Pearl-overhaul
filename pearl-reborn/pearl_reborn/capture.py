import mss
from PIL import Image
def capture_primary_monitor():
    with mss.mss() as sct:
        mon=sct.monitors[1]; shot=sct.grab(mon); return Image.frombytes("RGB",shot.size,shot.rgb)
