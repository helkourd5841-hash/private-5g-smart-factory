import json
import os
import random
import time

import paho.mqtt.client as mqtt

MQTT_HOST = os.getenv("MQTT_HOST", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "31883"))
DEVICE_ID = os.getenv("DEVICE_ID", "sensor-01")
INTERVAL = float(os.getenv("INTERVAL", "1"))
COUNT = int(os.getenv("COUNT", "10"))  # 0 = sans fin
LOG_FILE = os.getenv("LOG_FILE", f"sent_{DEVICE_ID}.csv")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.connect(MQTT_HOST, MQTT_PORT)
client.loop_start()

topic = f"factory/iot/{DEVICE_ID}/data"
seq = 0

with open(LOG_FILE, "w") as log:
    log.write("device_id,seq,ts\n")
    while COUNT == 0 or seq < COUNT:
        seq += 1
        ts = time.time()
        msg = {
            "device_id": DEVICE_ID,
            "seq": seq,
            "ts": ts,
            "temperature": round(random.uniform(60, 70), 1),
            "vibration": round(random.uniform(0.5, 1.0), 2),
        }
        client.publish(topic, json.dumps(msg), qos=1)
        log.write(f"{DEVICE_ID},{seq},{ts}\n")
        log.flush()
        print(f"envoyé seq={seq}")
        time.sleep(INTERVAL)

time.sleep(1)
client.loop_stop()
client.disconnect()
