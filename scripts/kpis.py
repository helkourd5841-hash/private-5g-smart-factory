import csv
import os
import statistics

FILES = {
    ("T1", "FIFO"): [
        "T1_FIFO_R1_final.csv", "T1_FIFO_R2.csv", "T1_FIFO_R3.csv"
    ],
    ("T1", "PRIORITY"): [
        "T1_PRIORITY_R1.csv", "T1_PRIORITY_R2.csv", "T1_PRIORITY_R3.csv"
    ],
    ("T2", "FIFO"): [
        "T2_FIFO_R1.csv", "T2_FIFO_R2.csv", "T2_FIFO_R3_final.csv"
    ],
    ("T2", "PRIORITY"): [
        "T2_PRIORITY_R1_final.csv", "T2_PRIORITY_R2_final.csv",
        "T2_PRIORITY_R3_final.csv"
    ],
    ("T3", "FIFO"): [
        "T3_FIFO_R1.csv", "T3_FIFO_R2_retry.csv", "T3_FIFO_R3_retry.csv"
    ],
    ("T3", "PRIORITY"): [
        "T3_PRIORITY_R1_retry.csv", "T3_PRIORITY_R2_retry.csv",
        "T3_PRIORITY_R3_final.csv"
    ],
}

BASE = "results/experiments"
OUTPUT = "results/traffic_manager_kpis.csv"


def percentile95(values):
    values = sorted(values)
    if not values:
        return 0
    return values[int(0.95 * (len(values) - 1))]


results = []

for (scenario, mode), filenames in FILES.items():
    run_means = []
    run_p95s = []
    run_jitters = []
    total_messages = 0
    devices = set()

    for filename in filenames:
        path = os.path.join(BASE, filename)

        with open(path, newline="") as f:
            rows = list(csv.DictReader(f))

        if not rows:
            raise ValueError(f"Fichier vide : {filename}")

        latencies = []
        by_device = {}

        for row in rows:
            latency = float(row["latency_ms"])
            latencies.append(latency)
            devices.add(row["device"])
            by_device.setdefault(row["device"], []).append(
                (int(row["seq"]), latency)
            )

        if len(rows) not in (600, 2500, 6000):
            raise ValueError(
                f"Nombre de messages inattendu dans {filename}: {len(rows)}"
            )

        jitter_values = []
        for messages in by_device.values():
            messages.sort()
            values = [lat for _, lat in messages]
            jitter_values.extend(
                abs(values[i] - values[i - 1])
                for i in range(1, len(values))
            )

        run_means.append(statistics.mean(latencies))
        run_p95s.append(percentile95(latencies))
        if jitter_values:
            run_jitters.append(statistics.mean(jitter_values))

        total_messages += len(rows)

    results.append({
        "scenario": scenario,
        "mode": mode,
        "runs": len(filenames),
        "devices": len(devices),
        "messages": total_messages,
        "mean_latency_ms": round(statistics.mean(run_means), 2),
        "p95_latency_ms": round(statistics.mean(run_p95s), 2),
        "jitter_ms": round(statistics.mean(run_jitters), 2),
    })

os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)

with open(OUTPUT, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

print("KPI calculés :")
for row in results:
    print(row)

print(f"\nRésultat enregistré : {OUTPUT}")
