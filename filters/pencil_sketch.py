import cv2
import numpy as np

def pencil_sketch(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    inverted_img = 255 - gray
    blurred = cv2.GaussianBlur(inverted_img, (21, 21), 0)

    sketch = cv2.divide(gray, 255 - blurred, scale=256)

    sketch = cv2.normalize(sketch, None, 0, 255, cv2.NORM_MINMAX)

    return sketch
