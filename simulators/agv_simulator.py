import json
import os
import time

import paho.mqtt.client as mqtt

MQTT_HOST = os.getenv("MQTT_HOST", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "31883"))
AGV_ID = os.getenv("AGV_ID", "agv-01")
INTERVAL = float(os.getenv("INTERVAL", "0.5"))
COUNT = int(os.getenv("COUNT", "10"))  # 0 = sans fin
LOG_FILE = os.getenv("LOG_FILE", f"sent_{AGV_ID}.csv")

running = True


def on_message(client, userdata, msg):
    global running
    cmd = msg.payload.decode().strip().upper()
    print(f"commande reçue : {cmd}")
    if cmd == "STOP":
        running = False
    elif cmd == "START":
        running = True


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_message = on_message
client.connect(MQTT_HOST, MQTT_PORT)
client.subscribe(f"factory/agv/{AGV_ID}/command", qos=0)
client.loop_start()

topic = f"factory/agv/{AGV_ID}/telemetry"
seq = 0
x = 0.0

with open(LOG_FILE, "w") as log:
    log.write("agv_id,seq,ts\n")
    while COUNT == 0 or seq < COUNT:
        seq += 1
        ts = time.time()
        if running:
            x += 0.5
        msg = {
            "agv_id": AGV_ID,
            "seq": seq,
            "ts": ts,
            "x": round(x, 1),
            "y": 3.4,
            "speed": 0.5 if running else 0.0,
            "battery": 80,
        }
        client.publish(topic, json.dumps(msg), qos=0)
        log.write(f"{AGV_ID},{seq},{ts}\n")
        log.flush()
        print(f"envoyé seq={seq}")
        time.sleep(INTERVAL)

time.sleep(1)
client.loop_stop()
client.disconnect()
