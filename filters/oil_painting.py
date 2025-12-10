import cv2
import numpy as np

def oil_painting(img, brush_size=7, roughness=1):
    img_8bit = cv2.convertScaleAbs(img)
    result_bgr = cv2.xphoto.oilPainting(img_8bit, size=brush_size, dynRatio=roughness)
    result_rgb = cv2.cvtColor(result_bgr, cv2.COLOR_BGR2RGB)
    return result_rgb
