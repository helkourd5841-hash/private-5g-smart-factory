
import os
import json
import time
from threading import Thread, Event

import paho.mqtt.client as mqtt

from classifier import classify_message
from validator import validate_message
from sequence_tracker import SequenceTracker
from queue_manager import QueueManager


MQTT_HOST = os.getenv("MQTT_HOST", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "31883"))

TOPICS = [
    ("factory/iot/+/data", 1),
    ("factory/agv/+/telemetry", 0),
]

sequence_tracker = SequenceTracker()
queue_manager = QueueManager()
stop_event = Event()


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connected to Mosquitto successfully")

        for topic, qos in TOPICS:
            client.subscribe(topic, qos=qos)
            print(f"Subscribed to {topic} with QoS {qos}")
    else:
        print(f"Connection failed: {reason_code}")


def on_message(client, userdata, msg):

    try:
        payload = json.loads(msg.payload.decode("utf-8"))

        # 1. Classification
        slice_id = classify_message(msg.topic)

        if slice_id is None:
            print(f"Unknown topic: {msg.topic}")
            return

        # 2. Validation
        is_valid, error = validate_message(slice_id, payload)

        if not is_valid:
            print(f"Invalid message: {error}")
            return

        # 3. Identify device
        if slice_id == "SLICE_IOT":
            device_id = payload["device_id"]
        else:
            device_id = payload["agv_id"]

        # 4. Add message to its slice queue
        message = {
            "topic": msg.topic,
            "payload": payload,
            "slice": slice_id,
            "device": device_id,
            "qos": msg.qos,
            "receive_time": time.time()
        }

        queue_manager.add_message(slice_id, message)

        print(
            f"Message queued: {device_id} "
            f"| Slice: {slice_id}"
        )

    except json.JSONDecodeError:
        print("Invalid JSON payload")

    except Exception as error:
        print(f"Reception error: {error}")


def process_messages():

    while not stop_event.is_set():

        message = queue_manager.get_next_message()

        if message is None:
            time.sleep(0.01)
            continue

        payload = message["payload"]
        device_id = message["device"]
        slice_id = message["slice"]

        seq = payload["seq"]

        sequence_status, missing_count = (
            sequence_tracker.check_sequence(device_id, seq)
        )

        processing_time = time.time()
        latency_ms = (
            processing_time - message["receive_time"]
        ) * 1000

        print("\nMessage processed")
        print(f"Device: {device_id}")
        print(f"Slice: {slice_id}")
        print(f"Sequence: {seq}")
        print(f"QoS: {message['qos']}")
        print(f"Sequence status: {sequence_status}")
        print(f"Queue processing delay: {latency_ms:.3f} ms")

        if sequence_status == "MISSING_MESSAGES":
            print(f"Missing messages: {missing_count}")

        elif sequence_status == "DUPLICATE":
            print("Warning: Duplicate message detected")

        elif sequence_status == "OUT_OF_ORDER":
            print("Warning: Out-of-order message detected")


def main():

    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id="traffic-manager-priority"
    )

    client.on_connect = on_connect
    client.on_message = on_message

    worker = Thread(target=process_messages, daemon=True)
    worker.start()

    print(f"Connecting to {MQTT_HOST}:{MQTT_PORT}...")

    try:
        client.connect(MQTT_HOST, MQTT_PORT, keepalive=60)
        client.loop_forever()

    except KeyboardInterrupt:
        print("\nStopping Traffic Manager...")

    finally:
        stop_event.set()
        client.disconnect()
        worker.join(timeout=2)


if __name__ == "__main__":
    main()
