import uuid

import pika

from database import create_task, update_task_status


def send_image_url_to_queue(img_url: str):
    task_id = str(uuid.uuid4())
    return enqueue_image(task_id, "url", source=img_url)


def send_image_path_to_queue(img_path: str):
    task_id = str(uuid.uuid4())
    return enqueue_image(task_id, "path", source=img_path)


def send_image_content_to_queue(img_name: str, img_content: bytes):
    task_id = str(uuid.uuid4())
    return enqueue_image(
        task_id,
        "upload",
        source=img_name,
        image_content=img_content,
    )


def enqueue_image(task_id, source_type, source, image_content=b""):
    create_task(task_id)
    try:
        update_task_status(task_id, "in_queue")
        send_image_data_to_queue(
            task_id,
            source_type,
            source,
            image_content,
        )
    except Exception as error:
        update_task_status(task_id, "failed", error=str(error))
        raise

    return task_id


def send_image_data_to_queue(task_id, source_type, source, image_content):
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host='localhost', port=8081)
    )

    try:
        channel = connection.channel()
        channel.queue_declare(
            queue='img_queue',
            durable=True,
            arguments={'x-queue-type': 'quorum'}
        )

        channel.basic_publish(
            exchange='',
            routing_key='img_queue',
            body=image_content,
            properties=pika.BasicProperties(
                delivery_mode=2,
                headers={
                    "task_id": task_id,
                    "source_type": source_type,
                    "source": source,
                },
            )
        )

        print(f" [x] Sent task {task_id} ({source_type})")
    finally:
        connection.close()
