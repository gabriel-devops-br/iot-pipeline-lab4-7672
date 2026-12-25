import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection():
    return psycopg.connect(DATABASE_URL)


def init_db():
    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                CREATE TABLE IF NOT EXISTS processed_events (
                    event_id VARCHAR(100) PRIMARY KEY,
                    device_id VARCHAR(100) NOT NULL,
                    temperature DOUBLE PRECISION NOT NULL,
                    humidity DOUBLE PRECISION NOT NULL,
                    event_timestamp TIMESTAMPTZ NOT NULL,
                    processed_at TIMESTAMPTZ DEFAULT NOW()
                );
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS event_attempts (
                    id BIGSERIAL PRIMARY KEY,
                    event_id VARCHAR(100),
                    outcome VARCHAR(20) NOT NULL,
                    reason TEXT,
                    received_at TIMESTAMPTZ DEFAULT NOW()
                );
            """)

    print("[DATABASE] Tabelas verificadas com sucesso.")


def register_event(event):
    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                INSERT INTO processed_events (
                    event_id,
                    device_id,
                    temperature,
                    humidity,
                    event_timestamp
                )
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (event_id) DO NOTHING
                RETURNING event_id;
            """, (
                event["event_id"],
                event["device_id"],
                event["temperature"],
                event["humidity"],
                event["timestamp"]
            ))

            inserted = cur.fetchone()

            if inserted:
                outcome = "processed"
                reason = None
            else:
                outcome = "duplicate"
                reason = "event_id já processado"

            cur.execute("""
                INSERT INTO event_attempts (event_id, outcome, reason)
                VALUES (%s, %s, %s);
            """, (event["event_id"], outcome, reason))

            return outcome


def register_invalid(event_id, reason):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO event_attempts (event_id, outcome, reason)
                VALUES (%s, 'invalid', %s);
            """, (event_id, reason))


def get_summary():
    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT COUNT(*) FROM event_attempts;
            """)
            total_received = cur.fetchone()[0]

            cur.execute("""
                SELECT
                    COUNT(*) FILTER (WHERE outcome = 'processed'),
                    COUNT(*) FILTER (WHERE outcome = 'duplicate'),
                    COUNT(*) FILTER (WHERE outcome = 'invalid')
                FROM event_attempts;
            """)
            processed, duplicates, invalid = cur.fetchone()

            cur.execute("""
                SELECT COUNT(*) FROM processed_events;
            """)
            total_events = cur.fetchone()[0]

            return {
                "device_id": "iot-device-7672",
                "total_received": total_received,
                "total_events": total_events,
                "total_processed": processed,
                "duplicates": duplicates,
                "invalid": invalid
            }
