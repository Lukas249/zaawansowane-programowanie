import json
import uuid

import pika


def send_image_to_queue(img_url):
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host='localhost', port=8081)
    )

    channel = connection.channel()

    channel.queue_declare(
        queue='img_queue',
        durable=True,
        arguments={'x-queue-type': 'quorum'}
    )

    task_id = uuid.uuid4()

    body = {
        "id": str(task_id),
        "url": img_url
    }

    channel.basic_publish(
        exchange='',
        routing_key='img_queue',
        body=json.dumps(body),
        properties=pika.BasicProperties(
            delivery_mode=2
        )
    )

    print(f" [x] Sent {json.dumps(body)}")

    connection.close()

    return task_id
