import os

import pika

from analyze_image import get_analyzed_image_result, get_number_of_people, get_extension
from database import update_task_status

connection = pika.BlockingConnection(
    pika.ConnectionParameters(host='localhost', port=8081)
)

channel = connection.channel()

channel.queue_declare(
    queue='img_queue',
    durable=True,
    arguments={'x-queue-type': 'quorum'}
)

print(' [*] Waiting for messages. To exit press CTRL+C')


def callback(ch, method, properties, body):
    task_id = None
    try:
        headers = properties.headers or {}
        task_id = headers["task_id"]
        source_type = headers["source_type"]
        source = headers["source"]

        update_task_status(task_id, "in_progress")

        analyzed_image_result = get_analyzed_image_result(
            source_type,
            source,
            body,
        )

        extension = get_extension(source)

        number_of_people = get_number_of_people(analyzed_image_result)
        os.makedirs("analyzed_images", exist_ok=True)

        filename = (
            "analyzed_images/"
            + task_id
            + "-"
            + str(number_of_people)
            + extension
        )
        analyzed_image_result.save(filename=filename)

        update_task_status(
            task_id,
            "done",
            number_of_people=number_of_people,
        )
        print(" [x] Done. Filename: " + filename)
    except Exception as error:
        print(f" [x] Task {task_id} failed: {error}")
        if task_id is not None:
            update_task_status(task_id, "failed", error=str(error))
    finally:
        ch.basic_ack(delivery_tag=method.delivery_tag)


channel.basic_qos(prefetch_count=1)

channel.basic_consume(
    queue='img_queue',
    on_message_callback=callback
)

try:
    channel.start_consuming()

except KeyboardInterrupt:
    print("Stopping worker...")
    connection.close()
