import json
import os
import time

import paho.mqtt.client as mqtt

MQTT_HOST = os.getenv("MQTT_HOST", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "31883"))
DURATION = float(os.getenv("DURATION", "30"))  # secondes, 0 = sans fin
OUT_FILE = os.getenv("OUT_FILE", "results/received.csv")

os.makedirs(os.path.dirname(OUT_FILE) or ".", exist_ok=True)
out = open(OUT_FILE, "w")
out.write("topic,device,seq,ts_sent,ts_recv,latency_ms\n")


def on_message(client, userdata, msg):
    ts_recv = time.time()
    try:
        data = json.loads(msg.payload)
    except ValueError:
        return
    if "seq" not in data or "ts" not in data:
        return
    device = data.get("device_id") or data.get("agv_id") or "?"
    latency = (ts_recv - data["ts"]) * 1000
    out.write(f"{msg.topic},{device},{data['seq']},{data['ts']},"
              f"{ts_recv},{latency:.2f}\n")
    out.flush()


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_message = on_message
client.connect(MQTT_HOST, MQTT_PORT)
client.subscribe("factory/iot/+/data", qos=1)
client.subscribe("factory/agv/+/telemetry", qos=0)
client.loop_start()

print("collecteur démarré")
start = time.time()
while DURATION == 0 or time.time() - start < DURATION:
    time.sleep(0.5)

client.loop_stop()
client.disconnect()
out.close()
print("collecteur terminé, résultats dans", OUT_FILE)
