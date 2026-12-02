from fastapi import FastAPI

from find_result_by_id import find_result_by_id
from producer import send_image_to_queue

app = FastAPI()


@app.get("/analyze_image")
async def analyze_image(url: str):
    task_id = send_image_to_queue(url)
    return {"taskID": task_id, "message": "Image successfully added to queue"}


@app.get("/check")
async def check(id: str):
    count_people = find_result_by_id(id)
    return {"taskID": id, "count_people": count_people}
