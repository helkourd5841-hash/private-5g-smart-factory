from collections import deque
from threading import Lock
import time
import pandas as pd


class DataManager:

    def __init__(self):
        self.iot_data = deque(maxlen=5000)
        self.agv_data = deque(maxlen=5000)
        self.timestamps = deque()
        self.total_iot = 0
        self.total_agv = 0
        self.iot_devices = set()
        self.agv_devices = set()
        self.lock = Lock()

    def add_message(self, topic, data):
        record = dict(data)
        record["topic"] = topic
        now = time.monotonic()

        with self.lock:
            if topic.startswith("factory/iot/"):
                self.iot_data.append(record)
                self.total_iot += 1
                self.iot_devices.add(topic.split("/")[2])

            elif topic.startswith("factory/agv/"):
                self.agv_data.append(record)
                self.total_agv += 1
                self.agv_devices.add(topic.split("/")[2])

            else:
                return

            self.timestamps.append(now)

            while self.timestamps and self.timestamps[0] < now - 5:
                self.timestamps.popleft()

    def get_iot_data(self):
        with self.lock:
            return pd.DataFrame(list(self.iot_data))

    def get_agv_data(self):
        with self.lock:
            return pd.DataFrame(list(self.agv_data))

    def get_stats(self):
        with self.lock:
            now = time.monotonic()

            while self.timestamps and self.timestamps[0] < now - 5:
                self.timestamps.popleft()

            return {
                "iot_messages": self.total_iot,
                "agv_messages": self.total_agv,
                "total_messages": self.total_iot + self.total_agv,
                "iot_devices": len(self.iot_devices),
                "agv_devices": len(self.agv_devices),
                "throughput": round(len(self.timestamps) / 5, 2)
            }
