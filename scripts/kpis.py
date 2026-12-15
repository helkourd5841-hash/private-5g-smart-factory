import csv
import glob
import os
import statistics
from collections import defaultdict

RECV_FILE = os.getenv("RECV_FILE", "results/received.csv")
LOG_DIR = os.getenv("LOG_DIR", "simulators/logs")
OUT_FILE = os.getenv("OUT_FILE", "results/kpis.csv")

recv = defaultdict(dict)  # appareil -> {seq: latence en ms}
with open(RECV_FILE) as f:
    for row in csv.DictReader(f):
        recv[row["device"]][int(row["seq"])] = float(row["latency_ms"])

sent = {}  # appareil -> nombre de messages envoyés
for path in glob.glob(os.path.join(LOG_DIR, "sent_*.csv")):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    if rows:
        device = rows[0].get("device_id") or rows[0].get("agv_id")
        sent[device] = len(rows)

groups = {"iot": [], "agv": []}
for device in sent:
    groups["agv" if device.startswith("agv") else "iot"].append(device)

header = ["type", "devices", "sent", "received", "loss_pct",
          "lat_mean_ms", "lat_median_ms", "lat_p95_ms", "lat_max_ms", "jitter_ms"]
results = []
for kind, devices in groups.items():
    if not devices:
        continue
    lat, jit = [], []
    n_sent = n_recv = 0
    for d in devices:
        n_sent += sent[d]
        seqs = sorted(recv.get(d, {}))
        n_recv += len(seqs)
        values = [recv[d][s] for s in seqs]
        lat += values
        jit += [abs(values[i] - values[i - 1]) for i in range(1, len(values))]
    loss = max(0.0, (n_sent - n_recv) / n_sent * 100)
    lat_sorted = sorted(lat)
    p95 = lat_sorted[int(0.95 * (len(lat_sorted) - 1))] if lat_sorted else 0
    mean = statistics.mean(lat) if lat else 0
    jitter = statistics.mean(jit) if jit else 0
    median = statistics.median(lat) if lat else 0
    maxi = max(lat) if lat else 0
    median = statistics.median(lat) if lat else 0
    maxi = max(lat) if lat else 0
    results.append([kind, len(devices), n_sent, n_recv, round(loss, 2),
                    round(mean, 2), round(median, 2), round(p95, 2), round(maxi, 2), round(jitter, 2)])

os.makedirs(os.path.dirname(OUT_FILE) or ".", exist_ok=True)
with open(OUT_FILE, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(results)

print(" | ".join(header))
for r in results:
    print(" | ".join(str(x) for x in r))
