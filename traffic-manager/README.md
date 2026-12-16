# Traffic Manager — Private 5G Smart Factory

## 1. Overview

The **Traffic Manager** is a Python-based component developed as part of the Private 5G Smart Factory project.

It receives telemetry messages from IoT sensors and Automated Guided Vehicles (AGVs) through an MQTT broker, validates incoming payloads, classifies traffic into logical slices, tracks message sequences, and manages message processing according to configurable queue policies.

The main objective is to evaluate application-level traffic differentiation and compare two message scheduling strategies:

- **FIFO:** First In, First Out scheduling.
- **Priority:** AGV messages are processed before IoT messages.

> **Scope:** This implementation provides application-level logical traffic differentiation. It does not implement actual 5G radio access network slicing or allocate physical radio resources.

## 2. Architecture and Message Flow

The Traffic Manager acts as an intermediate processing component between the MQTT broker and the data collection layer.

```text
        IoT Sensors                  AGV Simulators
             |                             |
             +-------------+---------------+
                           |
                           v
                    MQTT Broker
                     Mosquitto
                           |
                           v
                  Traffic Manager
                           |
                +----------+----------+
                |                     |
                v                     v
          Topic Classifier      Payload Validator
                |                     |
                +----------+----------+
                           |
                           v
                    Queue Manager
                           |
                 +---------+---------+
                 |                   |
                 v                   v
             IoT Queue           AGV Queue
             SLICE_IOT         SLICE_ROBOT
                 |                   |
                 +---------+---------+
                           |
                           v
                  Message Processing
                           |
              +------------+------------+
              |                         |
              v                         v
        Sequence Tracking         KPI Measurement
                                        |
                                        v
                                  CSV Results
```

### MQTT Topics

| Traffic source | MQTT topic | QoS | Logical slice |
|---|---|---:|---|
| IoT sensors | `factory/iot/+/data` | 1 | `SLICE_IOT` |
| AGV telemetry | `factory/agv/+/telemetry` | 0 | `SLICE_ROBOT` |

### Logical Traffic Classification

| Slice | Traffic type | Scheduling behavior |
|---|---|---|
| `SLICE_IOT` | Sensor measurements | Normal priority |
| `SLICE_ROBOT` | AGV telemetry | High priority |

## 3. Main Components

| File | Responsibility |
|---|---|
| `classifier.py` | Identifies the traffic type from MQTT topics. |
| `validator.py` | Validates JSON payloads, required fields and data types. |
| `sequence_tracker.py` | Detects duplicate, missing and out-of-order messages. |
| `queue_manager.py` | Implements FIFO and priority-based queue management. |
| `mqtt_client.py` | Handles MQTT communication, message reception, processing and CSV export. |
| `test_queue_manager.py` | Contains unit tests for queue management and scheduling behavior. |

## 4. Core Features

### 4.1 MQTT Message Reception

The Traffic Manager connects to the Mosquitto broker and subscribes to the configured IoT and AGV topics.

### 4.2 Payload Validation

Incoming JSON payloads are checked before entering the processing queues.

Validation includes:

- JSON structure and required fields.
- Expected data types.
- Numeric value validation.
- Device identification and sequence information.
- Timestamp validity.

Invalid messages are rejected rather than processed.

### 4.3 Message Sequence Tracking

The Sequence Tracker monitors message sequence numbers for each device.

It identifies the following conditions:

| Status | Description |
|---|---|
| `FIRST_MESSAGE` | First message received from a device. |
| `NORMAL` | Expected sequence received. |
| `DUPLICATE` | Previously received sequence number. |
| `MISSING_MESSAGES` | One or more sequence numbers are missing. |
| `OUT_OF_ORDER` | Message received in an unexpected sequence. |

### 4.4 Queue Management

Two scheduling modes are available.

**FIFO Mode**

All valid messages are inserted into a shared queue and processed in arrival order.

**Priority Mode**

Two independent queues are maintained:

- AGV queue: high priority.
- IoT queue: normal priority.

When both queues contain messages, the AGV queue is selected first.

This implements strict application-level priority scheduling.

> Under sustained AGV traffic, strict priority may increase IoT waiting time.

## 5. Installation and Dependencies

From the project root:

```bash
source .venv/bin/activate
```

Install the Traffic Manager dependencies:

```bash
python -m pip install -r traffic-manager/requirements.txt
```

The main dependencies are:

- Python 3
- Paho MQTT

The application communicates with the Mosquitto MQTT broker deployed in the project environment.

## 6. Configuration

The application supports the following environment variables:

| Variable | Default | Description |
|---|---|---|
| `MQTT_HOST` | `localhost` | MQTT broker hostname or IP address. |
| `MQTT_PORT` | `31883` | MQTT broker port. |
| `PRIORITY` | `on` | Enables or disables priority scheduling. |
| `PROCESS_MS` | `0` | Simulated processing time per message, in milliseconds. |
| `CSV_FILE` | `results/traffic_manager_results.csv` | CSV output path. |

### Scheduling Configuration

| Value | Behavior |
|---|---|
| `PRIORITY=off` | Shared FIFO queue. |
| `PRIORITY=on` | Separate queues with AGV priority. |

The default MQTT port depends on the deployment setup. For example, use port `1883` when connecting through the local Kubernetes port-forward, or the configured NodePort when connecting directly through the host network.

## 7. Running the Traffic Manager

Run the following commands from the project root.

### FIFO Mode

```bash
source .venv/bin/activate

PRIORITY=off \
PROCESS_MS=10 \
MQTT_PORT=1883 \
CSV_FILE=results/fifo_results.csv \
PYTHONPATH=traffic-manager \
python traffic-manager/mqtt_client.py
```

### Priority Mode

```bash
source .venv/bin/activate

PRIORITY=on \
PROCESS_MS=10 \
MQTT_PORT=1883 \
CSV_FILE=results/priority_results.csv \
PYTHONPATH=traffic-manager \
python traffic-manager/mqtt_client.py
```

The application displays its connection status, subscribed topics, scheduling mode, simulated processing time and CSV output location.

## 8. Performance Measurement and CSV Export

For each processed message, the Traffic Manager records:

| CSV field | Description |
|---|---|
| `device` | Device identifier. |
| `seq` | Message sequence number. |
| `ts` | Original simulator timestamp. |
| `processing_time` | Processing completion timestamp. |
| `slice` | Assigned logical traffic slice. |
| `latency_ms` | End-to-end latency in milliseconds. |
| `priority_mode` | Scheduling mode used during the experiment. |

### Latency Measurement

End-to-end latency is calculated as:

\[
L_{\mathrm{e2e}} =
(t_{\mathrm{completion}} - t_{\mathrm{source}}) \times 1000
\]

The application also reports queue processing delay, measured from message reception to processing completion.

**Important:** These are application-level measurements. They should not be interpreted as direct 5G radio latency measurements.

## 9. Experimental Evaluation

The Traffic Manager was evaluated using three workload scenarios to compare FIFO and Priority scheduling.

### 9.1 Experimental Setup

| Scenario | IoT devices | AGVs | Total devices | Messages per device | Total messages |
|---|---:|---:|---:|---:|---:|
| T1 — Low load | 5 | 1 | 6 | 100 | 600 |
| T2 — Medium load | 20 | 5 | 25 | 100 | 2,500 |
| T3 — High load | 50 | 10 | 60 | 100 | 6,000 |

Common experiment parameters:

- Message interval: 0.5 seconds.
- Simulated processing time: 10 ms per message.
- Scheduling modes: FIFO and Priority.
- Repetitions: 3 per scenario and scheduling mode.

This gives a total of **18 experimental runs**.

### 9.2 Results

The following values represent the average of three independent repetitions for each configuration.

P95 is calculated for each run and then averaged across the three repetitions.

| Scenario | Scheduling mode | Mean latency (ms) | Average P95 (ms) | Jitter (ms) |
|---|---|---:|---:|---:|
| T1 | FIFO | 47.09 | 84.47 | 15.97 |
| T1 | Priority | 41.22 | 75.69 | 13.21 |
| T2 | FIFO | 66.00 | 118.65 | 20.67 |
| T2 | Priority | 51.14 | 116.45 | 10.13 |
| T3 | FIFO | 23,166.27 | 46,279.82 | 487.10 |
| T3 | Priority | 16,910.83 | 32,699.40 | 285.29 |

**Jitter definition:** Jitter represents the mean absolute difference between consecutive message latencies for each device, with messages ordered by sequence number. Lower jitter indicates more stable latency.

### 9.3 Mean Latency Improvement

The relative reduction in mean latency is calculated as:

\[
\text{Improvement} =
\frac{L_{\mathrm{FIFO}}-L_{\mathrm{Priority}}}
{L_{\mathrm{FIFO}}}\times100
\]

| Scenario | Mean latency reduction |
|---|---:|
| T1 | 12.5% |
| T2 | 22.5% |
| T3 | 27.0% |

### 9.4 KPI Visualization

Two analysis scripts are available in the `scripts/` directory:

- `scripts/kpis.py`: calculates mean latency, P95 latency and jitter for each scenario and scheduling mode.
- `scripts/plot_kpis.py`: generates a graphical comparison of FIFO and Priority scheduling.

Run the analysis from the project root:

```bash
python scripts/kpis.py
python scripts/plot_kpis.py
```

Generated files:

| File | Description |
|---|---|
| `results/traffic_manager_kpis.csv` | Calculated KPI summary. |
| `results/traffic_manager_kpis.png` | Comparison graph of mean and P95 latency. |

The graph compares the two scheduling modes across T1, T2 and T3.

### 9.5 Results Interpretation

The experiments show that Priority scheduling provides a lower average latency than FIFO across the three tested workloads.

The improvement becomes more significant as the workload increases.

Priority scheduling also reduces the measured jitter in all three scenarios, indicating more stable latency in these experiments.

However, T3 reveals an important processing-capacity limitation.

With 60 devices transmitting one message every 0.5 seconds, the offered load is approximately 120 messages per second.

With one processing worker and a simulated processing time of 10 ms per message, the theoretical processing capacity is approximately 100 messages per second.

Consequently, the incoming message rate exceeds the processing capacity, causing queue accumulation and increased latency.

Priority scheduling improves the overall result but does not eliminate the capacity bottleneck.

## 10. Testing and Validation

Run the unit tests from the project root:

```bash
PYTHONPATH=traffic-manager \
python -m unittest discover \
-s traffic-manager \
-p "test_*.py" -v
```

The queue manager tests cover:

- Empty queue behavior.
- FIFO ordering.
- AGV priority over IoT messages.
- Priority behavior with multiple queued messages.

**Latest validation:** all four queue manager unit tests passed.

Additional MQTT integration checks covered:

- Successful broker connection and subscriptions.
- IoT and AGV classification.
- Payload validation.
- Message processing.
- Sequence tracking.
- CSV result generation.

The selected 18 experimental CSV files passed the integrity checks for expected message counts, device counts, 100 messages per device and zero duplicate `(device, sequence)` pairs.

## 11. Limitations and Future Improvements

Current limitations:

- The implementation uses a single processing worker.
- Strict priority scheduling can cause IoT starvation under sustained AGV traffic.
- High workloads can exceed the processing capacity.
- Latency measurements are application-level measurements, not actual 5G radio measurements.
- The implementation does not configure physical 5G network slices.

Possible future improvements:

- Introduce configurable worker concurrency.
- Implement weighted priority scheduling.
- Add queue-length and throughput monitoring.
- Evaluate message loss and waiting time separately for IoT and AGV traffic.
- Integrate the Traffic Manager with real 5G network slicing mechanisms.

## 12. Conclusion

The Traffic Manager implements application-level traffic differentiation for IoT and AGV communications in the Smart Factory environment.

Through MQTT message classification, payload validation, sequence tracking and configurable queue scheduling, the component provides a practical framework for evaluating FIFO and priority-based traffic management.

The experimental results demonstrate lower average latency and lower jitter with Priority scheduling across all three workload scenarios. They also highlight the importance of processing capacity when handling high-volume industrial telemetry.

The implementation therefore provides a foundation for further investigation into intelligent traffic management and QoS-oriented communication in Private 5G Smart Factory environments.
