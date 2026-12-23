import streamlit as st
import pandas as pd
import subprocess
import json
import re
from pathlib import Path

from mqtt_client import MQTTClient
from data_manager import DataManager
from config import MQTT_HOST, MQTT_PORT
import charts


st.set_page_config(
    page_title="Private 5G Smart Factory",
    page_icon="🏭",
    layout="wide"
)

BASE = Path(__file__).resolve().parent.parent


st.markdown("""
<style>
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

[data-testid="stMetric"] {
    background-color: #162235;
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 18px;
}

[data-testid="stMetricValue"] {
    color: #38BDF8;
}

[data-testid="stSidebar"] {
    border-right: 1px solid #334155;
}

h1, h2, h3 {
    color: #F1F5F9;
}
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def init_monitoring():
    manager = DataManager()
    client = MQTTClient(manager.add_message)
    client.start()
    return manager, client


manager, client = init_monitoring()


def kubectl_command(args):
    try:
        result = subprocess.run(
            ["kubectl"] + args,
            capture_output=True,
            text=True,
            timeout=5
        )

        if result.returncode == 0:
            return result.stdout

    except (OSError, subprocess.TimeoutExpired):
        pass

    return None


def get_pods():
    output = kubectl_command([
        "get", "pods", "-n", "default", "-o", "json"
    ])

    if output is None:
        return None

    pods = json.loads(output)
    records = []

    for pod in pods["items"]:
        statuses = pod["status"].get("containerStatuses", [])

        ready = sum(
            1 for c in statuses if c.get("ready")
        )

        total = len(pod["spec"]["containers"])

        restarts = sum(
            c.get("restartCount", 0) for c in statuses
        )

        records.append({
            "Component": pod["metadata"]["name"],
            "Ready": f"{ready}/{total}",
            "Status": pod["status"].get("phase", "Unknown"),
            "Restarts": restarts
        })

    return pd.DataFrame(records)


def parse_traffic_logs(logs):
    records = []

    for block in logs.split("Message processed")[1:]:
        record = {}

        fields = {
            "Device": r"Device:\s*(\S+)",
            "Slice": r"Slice:\s*(\S+)",
            "Sequence": r"Sequence:\s*(\d+)",
            "QoS": r"QoS:\s*(\d+)",
            "Status": r"Sequence status:\s*(\S+)",
            "Queue delay (ms)": (
                r"Queue processing delay:\s*([\d.]+)"
            ),
            "Latency (ms)": (
                r"End-to-end latency:\s*([\d.]+)"
            )
        }

        for name, pattern in fields.items():
            match = re.search(pattern, block)

            if match:
                record[name] = match.group(1)

        if "Device" in record and "Latency (ms)" in record:
            records.append(record)

    df = pd.DataFrame(records)

    for col in ["Latency (ms)", "Queue delay (ms)"]:
        if col in df.columns:
            df[col] = pd.to_numeric(
                df[col], errors="coerce"
            )

    return df


st.title("🏭 Private 5G Smart Factory")
st.caption("EDGE PLATFORM | INDUSTRIAL MONITORING")
st.divider()


st.sidebar.title("🏭 Smart Factory")
st.sidebar.caption("Edge Monitoring Platform")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "IoT Monitoring",
        "AGV Monitoring",
        "Traffic Manager",
        "Performance Analysis"
    ]
)

st.sidebar.divider()
st.sidebar.subheader("MQTT Configuration")
st.sidebar.write(f"Host: {MQTT_HOST}")
st.sidebar.write(f"Port: {MQTT_PORT}")
st.sidebar.caption("Refresh interval: 2 seconds")


@st.fragment(run_every="2s")
def display_dashboard():

    stats = manager.get_stats()
    iot = manager.get_iot_data()
    agv = manager.get_agv_data()

    if client.connected:
        st.success("● MQTT Broker Connected")
    else:
        st.error("● MQTT Broker Disconnected")

    if page == "Overview":

        st.header("System Overview")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Total Messages",
            stats["total_messages"]
        )

        c2.metric(
            "IoT Messages",
            stats["iot_messages"]
        )

        c3.metric(
            "AGV Messages",
            stats["agv_messages"]
        )

        c4.metric(
            "Throughput",
            f'{stats["throughput"]} msg/s'
        )

        left, right = st.columns(2)

        with left:
            st.subheader("Message Distribution")

            if stats["total_messages"] > 0:
                st.plotly_chart(
                    charts.message_distribution(stats)
                )
            else:
                st.info("Waiting for MQTT messages...")

        with right:
            st.subheader("Detected Devices")

            st.metric(
                "IoT Sensors",
                stats["iot_devices"]
            )

            st.metric(
                "AGV Robots",
                stats["agv_devices"]
            )

        st.subheader("Kubernetes Infrastructure")

        pods = get_pods()

        if pods is not None and not pods.empty:

            running = int(
                (pods["Status"] == "Running").sum()
            )

            completed = int(
                (pods["Status"] == "Succeeded").sum()
            )

            c1, c2, c3 = st.columns(3)

            c1.metric("Total Pods", len(pods))
            c2.metric("Running Pods", running)
            c3.metric("Completed Pods", completed)

            st.dataframe(
                pods,
                hide_index=True
            )

        else:
            st.warning("Kubernetes data unavailable")


    elif page == "IoT Monitoring":

        st.header("IoT Sensor Monitoring")

        c1, c2 = st.columns(2)

        c1.metric(
            "Received Messages",
            stats["iot_messages"]
        )

        c2.metric(
            "Detected Sensors",
            stats["iot_devices"]
        )

        if iot.empty:
            st.info("Waiting for IoT messages...")
            return

        if "device_id" in iot.columns:

            devices = sorted(
                iot["device_id"].dropna().unique().tolist()
            )

            selected = st.multiselect(
                "Filter by sensor",
                devices,
                default=devices,
                key="iot_filter"
            )

            iot = iot[iot["device_id"].isin(selected)]

        if iot.empty:
            st.info("Select at least one sensor")
            return

        if {"seq", "temperature", "device_id"} <= set(iot.columns):

            st.metric(
                "Average Temperature",
                f'{iot["temperature"].mean():.2f} °C'
            )

            st.plotly_chart(
                charts.iot_temperature(iot)
            )

        if {"seq", "vibration", "device_id"} <= set(iot.columns):
            st.plotly_chart(
                charts.iot_vibration(iot)
            )

        st.subheader("Latest IoT Messages")

        st.dataframe(
            iot.tail(15).iloc[::-1],
            hide_index=True
        )


    elif page == "AGV Monitoring":

        st.header("AGV Fleet Monitoring")

        c1, c2 = st.columns(2)

        c1.metric(
            "Received Messages",
            stats["agv_messages"]
        )

        c2.metric(
            "Detected AGVs",
            stats["agv_devices"]
        )

        if agv.empty:
            st.info("Waiting for AGV messages...")
            return

        if "agv_id" in agv.columns:

            devices = sorted(
                agv["agv_id"].dropna().unique().tolist()
            )

            selected = st.multiselect(
                "Filter by AGV",
                devices,
                default=devices,
                key="agv_filter"
            )

            agv = agv[agv["agv_id"].isin(selected)]

        if agv.empty:
            st.info("Select at least one AGV")
            return

        if {"x", "y", "agv_id"} <= set(agv.columns):
            st.plotly_chart(
                charts.agv_position(agv)
            )

        left, right = st.columns(2)

        with left:
            if {"seq", "speed", "agv_id"} <= set(agv.columns):
                st.plotly_chart(
                    charts.agv_speed(agv)
                )

        with right:
            if {"seq", "battery", "agv_id"} <= set(agv.columns):
                st.plotly_chart(
                    charts.agv_battery(agv)
                )

        st.subheader("Latest AGV Messages")

        st.dataframe(
            agv.tail(15).iloc[::-1],
            hide_index=True
        )


    elif page == "Traffic Manager":

        st.header("Traffic Manager Monitoring")

        logs = kubectl_command([
            "logs",
            "deployment/traffic-manager",
            "-n", "default",
            "--tail=300"
        ])

        if logs is None:
            st.warning("Traffic Manager unavailable")
            return

        df = parse_traffic_logs(logs)

        st.caption(
            "Metrics calculated from recent processing logs"
        )

        if not df.empty:

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Recent Processed Records",
                len(df)
            )

            c2.metric(
                "Recent Mean Latency",
                f'{df["Latency (ms)"].mean():.2f} ms'
            )

            c3.metric(
                "Recent P95 Latency",
                f'{df["Latency (ms)"].quantile(0.95):.2f} ms'
            )

            st.subheader("Traffic Classification")

            st.dataframe(
                df.tail(20).iloc[::-1],
                hide_index=True
            )

            if "Slice" in df.columns:
                st.subheader("Recent Slice Distribution")
                st.bar_chart(df["Slice"].value_counts())

            if "Status" in df.columns:
                st.subheader("Recent Sequence Status")
                st.bar_chart(df["Status"].value_counts())

        else:
            st.info("No complete processing records found")

        with st.expander("Raw Traffic Manager Logs"):
            st.code(logs)


    elif page == "Performance Analysis":

        st.header("Performance Analysis")

        st.caption(
            "Historical experimental results - FIFO vs PRIORITY"
        )

        path = BASE / "results" / "traffic_manager_kpis.csv"

        if not path.exists():
            st.warning("KPI CSV file not found")
            return

        df = pd.read_csv(path)

        st.subheader("Experimental KPI Summary")

        st.dataframe(df, hide_index=True)

        group = st.radio(
            "Select workload",
            ["T1 / T2", "T3", "All Scenarios"],
            horizontal=True
        )

        if group == "T1 / T2":
            filtered = df[
                df["scenario"].isin(["T1", "T2"])
            ]

        elif group == "T3":
            filtered = df[df["scenario"] == "T3"]

        else:
            filtered = df

        if filtered.empty:
            st.info("No data for selected workload")
            return

        st.plotly_chart(
            charts.compare_kpis(
                filtered,
                "mean_latency_ms",
                "Mean Latency - FIFO vs PRIORITY"
            )
        )

        st.plotly_chart(
            charts.compare_kpis(
                filtered,
                "p95_latency_ms",
                "P95 Latency - FIFO vs PRIORITY"
            )
        )

        st.plotly_chart(
            charts.compare_kpis(
                filtered,
                "jitter_ms",
                "Jitter - FIFO vs PRIORITY"
            )
        )

        st.download_button(
            "Download KPI Results",
            data=df.to_csv(index=False),
            file_name="traffic_manager_kpis.csv",
            mime="text/csv"
        )


display_dashboard()

st.divider()
st.caption(
    "Private 5G Smart Factory | K3s - MQTT - Edge Computing"
)
