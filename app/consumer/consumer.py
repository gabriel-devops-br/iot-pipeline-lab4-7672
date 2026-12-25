import os
import json
import math
import pika

from datetime import datetime
from dotenv import load_dotenv

from app.database.db import (
    init_db,
    register_event,
    register_invalid
)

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

MAIN_QUEUE = os.getenv("RABBITMQ_QUEUE")
DLX = os.getenv("RABBITMQ_DLX")
DLQ = os.getenv("RABBITMQ_DLQ")

channel.exchange_declare(
    exchange=DLX,
    exchange_type="direct",
    durable=True
)

channel.queue_declare(
    queue=DLQ,
    durable=True
)

channel.queue_bind(
    exchange=DLX,
    queue=DLQ,
    routing_key="invalid"
)

channel.queue_declare(
    queue=MAIN_QUEUE,
    durable=True,
    arguments={
        "x-dead-letter-exchange": DLX,
        "x-dead-letter-routing-key": "invalid"
    }
)

channel.basic_qos(prefetch_count=1)


def validate_event(event):
    if not isinstance(event, dict):
        raise ValueError("Mensagem deve ser um objeto JSON")

    required = [
        "event_id",
        "device_id",
        "temperature",
        "humidity",
        "timestamp"
    ]

    for field in required:
        if field not in event:
            raise ValueError(f"Campo obrigatório ausente: {field}")

    if not isinstance(event["event_id"], str) or not event["event_id"].strip():
        raise ValueError("event_id inválido")

    if event["device_id"] != DEVICE_ID:
        raise ValueError("device_id não corresponde ao laboratório 7672")

    for field in ("temperature", "humidity"):
        value = event[field]

        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{field} deve ser numérico")

        if not math.isfinite(value):
            raise ValueError(f"{field} deve ser um número finito")

    if not -40 <= event["temperature"] <= 85:
        raise ValueError("Temperatura fora do intervalo permitido")

    if not 0 <= event["humidity"] <= 100:
        raise ValueError("Umidade fora do intervalo permitido")

    if not isinstance(event["timestamp"], str):
        raise ValueError("timestamp inválido")

    try:
        datetime.fromisoformat(
            event["timestamp"].replace("Z", "+00:00")
        )
    except ValueError:
        raise ValueError("timestamp não está em formato ISO válido")


def callback(ch, method, properties, body):
    event_id = None

    try:
        event = json.loads(body)
        if isinstance(event, dict):
            event_id = event.get("event_id")

        validate_event(event)

        result = register_event(event)

        if result == "processed":
            print(
                f"[CONSUMER] Evento processado | "
                f"event_id={event_id}"
            )

        elif result == "duplicate":
            print(
                f"[CONSUMER] Evento duplicado ignorado | "
                f"event_id={event_id}"
            )

        ch.basic_ack(delivery_tag=method.delivery_tag)

    except (json.JSONDecodeError, ValueError) as error:
        reason = str(error)

        register_invalid(event_id, reason)

        print(
            f"[CONSUMER] Evento inválido | "
            f"event_id={event_id} | motivo={reason}"
        )

        ch.basic_reject(
            delivery_tag=method.delivery_tag,
            requeue=False
        )

    except Exception as error:
        print(f"[ERROR] Falha no processamento: {error}")

        ch.basic_nack(
            delivery_tag=method.delivery_tag,
            requeue=True
        )


if __name__ == "__main__":
    init_db()

    print("[CONSUMER] Aguardando eventos IoT...")

    channel.basic_consume(
        queue=MAIN_QUEUE,
        on_message_callback=callback,
        auto_ack=False
    )

    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        print("\n[CONSUMER] Encerrando consumidor...")
        channel.stop_consuming()
        connection.close()
