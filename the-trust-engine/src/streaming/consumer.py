
import json
from kafka import KafkaConsumer


# Connect to Kafka and subscribe to the topic
consumer = KafkaConsumer(
    "agent-interactions",
    bootstrap_servers="localhost:9092",
    auto_offset_reset="earliest",
    enable_auto_commit=True,
    value_deserializer=lambda value: json.loads(value.decode("utf-8")),
    consumer_timeout_ms=5000
)


print("Listening for agent interactions...")

for message in consumer:
    print("Received event:", message.value)

consumer.close()
