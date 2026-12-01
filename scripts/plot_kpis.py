import csv
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

RECV_FILE = os.getenv("RECV_FILE", "results/received.csv")
KPI_FILE = os.getenv("KPI_FILE", "results/kpis.csv")
OUT_FILE = os.getenv("OUT_FILE", "results/kpis.png")

lat = {"iot": [], "agv": []}
with open(RECV_FILE) as f:
    for row in csv.DictReader(f):
        kind = "agv" if row["device"].startswith("agv") else "iot"
        lat[kind].append(float(row["latency_ms"]))

loss = {}
with open(KPI_FILE) as f:
    for row in csv.DictReader(f):
        loss[row["type"]] = float(row["loss_pct"])

labels = [k for k in lat if lat[k]]
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))

ax1.boxplot([lat[k] for k in labels], tick_labels=labels)
ax1.set_title("Latence par type d'appareil")
ax1.set_ylabel("Latence (ms)")

bars = ax2.bar(list(loss.keys()), list(loss.values()))
ax2.bar_label(bars, fmt="%.1f %%")
ax2.set_title("Taux de perte")
ax2.set_ylabel("Perte (%)")
ax2.set_ylim(0, max(5, max(loss.values()) + 1))

plt.tight_layout()
os.makedirs(os.path.dirname(OUT_FILE) or ".", exist_ok=True)
plt.savefig(OUT_FILE, dpi=150)
print("graphique créé :", OUT_FILE)
