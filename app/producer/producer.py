import json
import os
import pika
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

DEVICE_ID = "iot-device-7672"

credentials = pika.PlainCredentials(
    os.getenv("RABBITMQ_USER"),
    os.getenv("RABBITMQ_PASSWORD")
)

connection = pika.BlockingConnection(
    pika.ConnectionParameters(
        host=os.getenv("RABBITMQ_HOST", "127.0.0.1"),
        port=int(os.getenv("RABBITMQ_PORT", "5672")),
        credentials=credentials
    )
)

channel = connection.channel()

channel.exchange_declare(
    exchange="iot.events.exchange.7672",
    exchange_type="direct",
    durable=True
)

channel.queue_declare(
    queue=os.getenv("RABBITMQ_QUEUE"),
    durable=True,
    arguments={
        "x-dead-letter-exchange": os.getenv("RABBITMQ_DLX"),
        "x-dead-letter-routing-key": "invalid"
    }
)

channel.queue_bind(
    exchange="iot.events.exchange.7672",
    queue=os.getenv("RABBITMQ_QUEUE"),
    routing_key="sensor"
)

def publish_event(event, description):
    channel.basic_publish(
        exchange="iot.events.exchange.7672",
        routing_key="sensor",
        body=json.dumps(event),
        properties=pika.BasicProperties(
            delivery_mode=2,
            content_type="application/json"
        )
    )

    print(
        f"[INGESTION] {description} | "
        f"event_id={event.get('event_id')} | "
        f"device_id={event.get('device_id')}"
    )


timestamp = datetime.now(timezone.utc).isoformat()

event_001 = {
    "event_id": "sensor-7672-001",
    "device_id": DEVICE_ID,
    "temperature": 27.5,
    "humidity": 65.0,
    "timestamp": timestamp
}

event_002 = {
    "event_id": "sensor-7672-002",
    "device_id": DEVICE_ID,
    "temperature": 29.0,
    "humidity": 70.0,
    "timestamp": timestamp
}

invalid_event = {
    "event_id": "sensor-7672-003",
    "device_id": DEVICE_ID,
    "temperature": 150.0,
    "humidity": 70.0,
    "timestamp": timestamp
}

publish_event(event_001, "Evento válido 1")
publish_event(event_001, "Evento duplicado")
publish_event(event_002, "Evento válido 2")
publish_event(invalid_event, "Evento inválido")

connection.close()

print("[INGESTION] Publicação concluída.")
