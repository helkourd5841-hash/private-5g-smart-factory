import os
import subprocess
import sys

NB_IOT = int(os.getenv("NB_IOT", "5"))
NB_AGV = int(os.getenv("NB_AGV", "1"))
COUNT = os.getenv("COUNT", "20")
INTERVAL = os.getenv("INTERVAL", "1")
LOG_DIR = os.getenv("LOG_DIR", "logs")

os.makedirs(LOG_DIR, exist_ok=True)
procs = []

for i in range(1, NB_IOT + 1):
    env = dict(os.environ, DEVICE_ID=f"sensor-{i:02d}", COUNT=COUNT,
               INTERVAL=INTERVAL,
               LOG_FILE=f"{LOG_DIR}/sent_sensor-{i:02d}.csv")
    procs.append(subprocess.Popen(
        [sys.executable, "iot_simulator.py"], env=env,
        stdout=subprocess.DEVNULL))

for i in range(1, NB_AGV + 1):
    env = dict(os.environ, AGV_ID=f"agv-{i:02d}", COUNT=COUNT,
               INTERVAL=INTERVAL,
               LOG_FILE=f"{LOG_DIR}/sent_agv-{i:02d}.csv")
    procs.append(subprocess.Popen(
        [sys.executable, "agv_simulator.py"], env=env,
        stdout=subprocess.DEVNULL))

print(f"{NB_IOT} capteurs + {NB_AGV} AGV lancés")
for p in procs:
    p.wait()
print("terminé, journaux dans", LOG_DIR)
