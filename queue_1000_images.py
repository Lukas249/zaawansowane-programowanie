import os

import requests


IMAGE_COUNT = 100
API_URL = "http://127.0.0.1:8000"
IMAGE_URL = "https://picsum.photos/seed/{}/320/240"


def queue_images(image_count=IMAGE_COUNT, api_url=API_URL):
    with requests.Session() as session:
        for image_number in range(1, image_count + 1):
            image_response = session.get(
                IMAGE_URL.format(image_number),
                timeout=30,
            )
            image_response.raise_for_status()

            if not image_response.headers.get("content-type", "").startswith("image/"):
                raise ValueError(f"Image source returned a non-image for item {image_number}")

            response = session.post(
                f"{api_url}/analyze_image_from_upload",
                files={
                    "file": (
                        f"image-{image_number}.jpg",
                        image_response.content,
                        "image/jpeg",
                    )
                },
                timeout=30,
            )
            response.raise_for_status()
            print(f"Image number: {image_number}")
        print(f"All Queued")


if __name__ == "__main__":
    queue_images()
