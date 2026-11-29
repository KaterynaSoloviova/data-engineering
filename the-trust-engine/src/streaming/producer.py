
import json
from kafka import KafkaProducer


def create_producer():
    """
    Create a connection to Kafka.
    """

    return KafkaProducer(
        bootstrap_servers="localhost:9092",
        value_serializer=lambda value: json.dumps(value).encode("utf-8")
    )


def send_interaction_event(producer, event):
    """
    Send one agent interaction event to Kafka.
    """

    producer.send(
        "agent-interactions",
        value=event
    )


def close_producer(producer):
    """
    Flush pending events and close the connection.
    """

    producer.flush()
    producer.close()


if __name__ == "__main__":

    producer = create_producer()

    test_event = {
        "agent_1_id": 1,
        "agent_2_id": 2,
        "agent_1_action": "C",
        "agent_2_action": "D",
        "agent_1_score": 0,
        "agent_2_score": 4,
        "round": 1
    }

    send_interaction_event(producer, test_event)

    close_producer(producer)

    print("Test event sent successfully!")
