import csv
import os
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

INPUT = "results/traffic_manager_kpis.csv"
OUTPUT = "results/traffic_manager_kpis.png"

with open(INPUT, newline="") as f:
    data = list(csv.DictReader(f))

scenarios = ["T1", "T2", "T3"]
modes = ["FIFO", "PRIORITY"]
metrics = [
    ("mean_latency_ms", "Latence moyenne (ms)"),
    ("p95_latency_ms", "Latence P95 (ms)"),
]

fig, axes = plt.subplots(1, 2, figsize=(12, 5))
x = np.arange(len(scenarios))
width = 0.35

for ax, (metric, title) in zip(axes, metrics):
    for i, mode in enumerate(modes):
        values = []
        for scenario in scenarios:
            row = next(
                r for r in data
                if r["scenario"] == scenario and r["mode"] == mode
            )
            values.append(float(row[metric]))

        ax.bar(x + (i - 0.5) * width, values, width, label=mode)

    ax.set_title(title)
    ax.set_xticks(x)
    ax.set_xticklabels(scenarios)
    ax.set_xlabel("Scénario de charge")
    ax.set_ylabel("Millisecondes")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)

fig.suptitle("Comparaison FIFO / Priority – Traffic Manager")
plt.tight_layout()

os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
plt.savefig(OUTPUT, dpi=150)
print("Graphique créé :", OUTPUT)
