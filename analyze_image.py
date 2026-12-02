import cv2
import numpy as np
import requests
from ultralytics import YOLO

model = YOLO("yolo11n.pt")


def analyze_image(img_url):
    resp = requests.get(img_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
    img = cv2.imdecode(np.frombuffer(resp.content, np.uint8), cv2.IMREAD_COLOR)
    results = model(source=img, classes=[0], verbose=False)
    return results[0]
