# Traffic Manager – Private 5G Smart Factory

## 1. Overview

The Traffic Manager is a Python-based component that receives MQTT messages from IoT sensors and AGV (Automated Guided Vehicles), validates them, classifies them into logical network slices, and processes them using separate priority queues.

The objective is to simulate application-level traffic differentiation in a Smart Factory environment.

**Note:** This project implements logical slicing at the application level. It does not implement real 5G radio slicing.

## 2. Logical Slices

| Traffic type | Logical slice | MQTT QoS | Priority |
|---|---|---:|---|
| IoT sensor data | `SLICE_IOT` | 1 | Normal |
| AGV telemetry | `SLICE_ROBOT` | 0 | High |

### MQTT topics

- IoT: `factory/iot/+/data`
- AGV: `factory/agv/+/telemetry`

## 3. Main Components

| File | Responsibility |
|---|---|
| `classifier.py` | Classifies messages according to their MQTT topics. |
| `validator.py` | Checks JSON payload structure, required fields and data types. |
| `sequence_tracker.py` | Detects duplicate, missing and out-of-order messages using sequence numbers. |
| `queue_manager.py` | Manages separate IoT and AGV queues and gives AGV messages priority. |
| `mqtt_client.py` | Connects to the MQTT broker, subscribes to topics, receives and processes messages. |
| `test_queue_manager.py` | Contains unit tests for queue behavior and priority. |

## 4. Processing Workflow

1. Connect to the Mosquitto MQTT broker.
2. Subscribe to IoT and AGV telemetry topics.
3. Receive incoming MQTT messages.
4. Decode and classify each message.
5. Validate the payload.
6. Add valid messages to the corresponding logical slice queue.
7. Process AGV messages before IoT messages when both queues contain messages.
8. Track sequence numbers and calculate queue processing delay.

## 5. Installation

Activate the project's virtual environment:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r traffic-manager/requirements.txt
```

## 6. Configuration

The MQTT connection uses environment variables:

| Variable | Default value | Description |
|---|---|---|
| `MQTT_HOST` | `localhost` | MQTT broker address |
| `MQTT_PORT` | `31883` | MQTT broker port |

These defaults are intended for execution from the Ubuntu host with the project's NodePort service.

## 7. Running the Traffic Manager

From the project root:

```bash
source .venv/bin/activate

PYTHONPATH=traffic-manager python traffic-manager/mqtt_client.py
```

The application connects to Mosquitto and subscribes to the configured topics.

## 8. Running Unit Tests

```bash
PYTHONPATH=traffic-manager python -m unittest discover -s traffic-manager -p "test_*.py" -v
```

The tests verify:

- Empty queue behavior.
- FIFO ordering within each queue.
- AGV priority when both queues contain messages.
- Priority with multiple queued messages.

## 9. Current Test Results

All four queue manager unit tests passed.

MQTT integration tests also confirmed:

- Successful broker connection and subscriptions.
- Correct IoT and AGV classification.
- Payload validation.
- Message processing.
- Sequence tracking from 1 to 10 without detected gaps or out-of-order messages in the sequential simulator test.

## 10. Limitations

- Priority is applied to messages already waiting in the queues.
- Strict priority may cause IoT starvation under sustained AGV traffic.
- Queue processing delay is an application-level measurement, not real 5G network latency.
- The implementation simulates logical slicing and does not configure physical 5G radio resources.
