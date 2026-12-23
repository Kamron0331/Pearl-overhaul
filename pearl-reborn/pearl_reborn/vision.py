from pathlib import Path
import numpy as np
from PIL import Image
from .capture import capture_primary_monitor

def match_template(template_path, threshold=0.88):
    try:
        import cv2
    except ImportError as e: raise RuntimeError("Install opencv-python to use visual matching") from e
    screen=np.asarray(capture_primary_monitor().convert("RGB"))[:,:,::-1].copy()
    template=cv2.imread(str(Path(template_path)),cv2.IMREAD_COLOR)
    if template is None: raise ValueError("Could not load template image")
    if template.shape[0]>screen.shape[0] or template.shape[1]>screen.shape[1]: raise ValueError("Template is larger than the screen")
    result=cv2.matchTemplate(screen,template,cv2.TM_CCOEFF_NORMED)
    _,score,_,loc=cv2.minMaxLoc(result)
    h,w=template.shape[:2]
    return {"found":score>=threshold,"score":float(score),"center":(loc[0]+w//2,loc[1]+h//2),"bounds":(loc[0],loc[1],w,h)}

def read_screen_text():
    try: import pytesseract
    except ImportError as e: raise RuntimeError("Install pytesseract and the Tesseract OCR application") from e
    return pytesseract.image_to_string(capture_primary_monitor())
