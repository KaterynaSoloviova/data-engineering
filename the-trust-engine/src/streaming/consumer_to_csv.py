
import json
import csv

from pathlib import Path
from kafka import KafkaConsumer


# Define the project directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Define the output CSV file
OUTPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "simulation"
    / "kafka_interactions.csv"
)

# Define CSV columns
FIELDNAMES = [
    "event_timestamp",
    "event_number",
    "agent_1_id",
    "agent_2_id",
    "round",
    "agent_1_action",
    "agent_2_action",
    "agent_1_score",
    "agent_2_score"
]


# Create Kafka Consumer
consumer = KafkaConsumer(
    "agent-interactions",
    bootstrap_servers="localhost:9092",
    group_id="trust-engine-csv-consumer",
    auto_offset_reset="earliest",
    enable_auto_commit=False,
    value_deserializer=lambda value: json.loads(
        value.decode("utf-8")
    ),
    consumer_timeout_ms=5000
)


# Create output directory if it does not exist
OUTPUT_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

events_written = 0

try:
    with OUTPUT_PATH.open(
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=FIELDNAMES,
            extrasaction="ignore"
        )

        # Write CSV header only for a new file
        if file.tell() == 0:
            writer.writeheader()

        print("Listening for Kafka events...")

        for message in consumer:

            event = message.value

            writer.writerow(event)
            events_written += 1

            print(
                f"Event {events_written} saved to CSV"
            )

    # Save the consumer's reading position
    consumer.commit()

finally:
    consumer.close()


print("\nCSV EXPORT COMPLETED")
print("Events written:", events_written)
print("Output file:", OUTPUT_PATH)
