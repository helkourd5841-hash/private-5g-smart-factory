
import os
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("results/traffic_manager_kpis.csv")

os.makedirs("results", exist_ok=True)

scenarios = [
    (["T1", "T2"], "results/traffic_manager_t1_t2.png"),
    (["T3"], "results/traffic_manager_t3.png"),
]

metrics = [
    ("mean_latency_ms", "Latence moyenne (ms)"),
    ("p95_latency_ms", "Latence P95 (ms)"),
    ("jitter_ms", "Jitter moyen (ms)"),
]

for selected, filename in scenarios:
    subset = df[df["scenario"].isin(selected)]

    fig, axes = plt.subplots(1, 3, figsize=(16, 5))

    for ax, (column, title) in zip(axes, metrics):
        pivot = subset.pivot(
            index="scenario",
            columns="mode",
            values=column
        ).reindex(columns=["FIFO", "PRIORITY"])

        pivot.plot(kind="bar", ax=ax)

        ax.set_title(title)
        ax.set_xlabel("Scénario")
        ax.set_ylabel("ms")
        ax.tick_params(axis="x", rotation=0)
        ax.grid(axis="y", alpha=0.3)
        ax.legend(title="Mode")

    fig.suptitle(
        "Comparaison FIFO vs PRIORITY - " + ", ".join(selected)
    )

    fig.tight_layout()
    fig.savefig(filename, dpi=300, bbox_inches="tight")
    plt.close(fig)

    print(f"Graphique généré : {filename}")

print("\nTous les graphiques ont été générés.")

