from fastapi import FastAPI, File, HTTPException, UploadFile

from analyze_image import get_analyzed_image_result, get_number_of_people
from database import get_task
from producer import (
    send_image_content_to_queue,
    send_image_url_to_queue,
    send_image_path_to_queue,
)

app = FastAPI()


@app.get("/count_people_on_image")
def analyze_image_from_path(path: str):
    try:
        analyzed_image_result = get_analyzed_image_result("path", path, open(path, "rb").read())
        return {"number_of_people": get_number_of_people(analyzed_image_result)}
    except Exception as e:
        return {"error": "Internal Server Error"}


@app.get("/analyze_image_from_url")
def analyze_image_from_url(url: str):
    task_id = send_image_url_to_queue(url)
    return {"taskID": task_id, "message": "Image successfully added to queue"}


@app.get("/analyze_image_from_disk")
def analyze_image_from_path(path: str):
    task_id = send_image_path_to_queue(path)
    return {"taskID": task_id, "message": "Image successfully added to queue"}


@app.post("/analyze_image_from_upload")
def analyze_image_from_upload(file: UploadFile = File(...)):
    image_content = file.file.read()
    if not image_content:
        raise HTTPException(status_code=400, detail="Uploaded image is empty")

    task_id = send_image_content_to_queue(file.filename or "image.jpg", image_content)
    return {"taskID": task_id, "message": "Image successfully added to queue"}


@app.get("/check")
def check(id: str):
    task = get_task(id)
    response = {
        "taskID": id,
        "task_status": task["status"] if task else "not_found",
    }

    if task and task["number_of_people"] is not None:
        response["number_of_people"] = task["number_of_people"]
    if task and task["error"]:
        response["error"] = task["error"]

    return response
