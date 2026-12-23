import os
from dotenv import load_dotenv

load_dotenv()

MQTT_HOST = os.getenv("MQTT_HOST", "127.0.0.1")
MQTT_PORT = int(os.getenv("MQTT_PORT", "31883"))

TOPIC_IOT = "factory/iot/+/data"
TOPIC_AGV = "factory/agv/+/telemetry"
