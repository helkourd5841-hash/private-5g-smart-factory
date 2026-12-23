import json
import paho.mqtt.client as mqtt
from config import MQTT_HOST, MQTT_PORT, TOPIC_IOT, TOPIC_AGV


class MQTTClient:

    def __init__(self, message_handler):
        self.message_handler = message_handler
        self.connected = False

        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2
        )

        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        self.client.on_disconnect = self.on_disconnect

    def on_connect(self, client, userdata, flags,
                   reason_code, properties):

        self.connected = reason_code == 0

        if self.connected:
            client.subscribe(TOPIC_IOT, qos=1)
            client.subscribe(TOPIC_AGV, qos=0)
            print("Connecté à Mosquitto")
        else:
            print(f"Erreur MQTT : {reason_code}")

    def on_message(self, client, userdata, msg):
        try:
            data = json.loads(msg.payload.decode())

            if isinstance(data, dict):
                self.message_handler(msg.topic, data)

        except (ValueError, UnicodeDecodeError) as e:
            print(f"Message invalide : {e}")

    def on_disconnect(self, client, userdata, flags,
                      reason_code, properties):
        self.connected = False

    def start(self):
        self.client.connect_async(MQTT_HOST, MQTT_PORT, 60)
        self.client.loop_start()

    def stop(self):
        self.client.disconnect()
        self.client.loop_stop()
