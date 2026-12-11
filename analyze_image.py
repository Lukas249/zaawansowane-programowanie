import os
from urllib.parse import urlparse

import cv2
import numpy as np
import requests
from ultralytics import YOLO

model = YOLO("yolo11n.pt")


def analyze_image_from_url(img_url):
    resp = requests.get(img_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
    resp.raise_for_status()
    return analyze_image_from_bytes(resp.content)


def analyze_image_from_path(path):
    with open(path, "rb") as image_file:
        return analyze_image_from_bytes(image_file.read())


def analyze_image_from_bytes(image_content):
    img = cv2.imdecode(np.frombuffer(image_content, np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Could not decode image content")

    results = model(source=img, classes=[0], verbose=False)
    return results[0]


def get_extension(source):
    return os.path.splitext(urlparse(source).path)[1] or ".jpg"


def get_analyzed_image_result(source_type, source, image_content):
    if source_type == "url":
        return analyze_image_from_url(source)
    if source_type == "path":
        return analyze_image_from_path(source)
    if source_type == "upload":
        return analyze_image_from_bytes(image_content)
    raise ValueError(f"Unsupported image source type: {source_type}")


def get_number_of_people(analyzed_image_result):
    return len(analyzed_image_result.boxes)
