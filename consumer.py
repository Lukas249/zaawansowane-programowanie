import json

import pika

from analyze_image import analyze_image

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
    body_parsed = json.loads(body)

    analyzed_image_result = analyze_image(body_parsed["url"])

    extension = body_parsed["url"].split(".")[-1]

    number_of_people = len(analyzed_image_result.boxes)

    filename = "analyzed_images/" + body_parsed["id"] + "-" + str(number_of_people) + "." + extension

    analyzed_image_result.save(filename=filename)

    print(" [x] Done. Filename: " + filename)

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
