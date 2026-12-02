
import math


def validate_message(slice_id, payload):
    """
    Validate MQTT message structure and data types.
    Returns (is_valid, error_message).
    """

    if not isinstance(payload, dict):
        return False, "Payload must be a JSON object"

    if slice_id == "SLICE_IOT":
        required_fields = [
            "device_id", "seq", "ts", "temperature", "vibration"
        ]
        device_field = "device_id"
        numeric_fields = ["temperature", "vibration"]

    elif slice_id == "SLICE_ROBOT":
        required_fields = [
            "agv_id", "seq", "ts", "x", "y", "speed", "battery"
        ]
        device_field = "agv_id"
        numeric_fields = ["x", "y", "speed", "battery"]

    else:
        return False, "Unknown slice"

    # Check required fields
    for field in required_fields:
        if field not in payload:
            return False, f"Missing field: {field}"

    # Check device ID
    if not isinstance(payload[device_field], str) or not payload[device_field].strip():
        return False, f"Invalid {device_field}"

    # Check sequence number
    seq = payload["seq"]
    if not isinstance(seq, int) or isinstance(seq, bool) or seq < 1:
        return False, "Invalid sequence number"

    # Check timestamp
    ts = payload["ts"]
    if (
        not isinstance(ts, (int, float))
        or isinstance(ts, bool)
        or not math.isfinite(ts)
    ):
        return False, "Invalid timestamp"

    # Check numeric measurements
    for field in numeric_fields:
        value = payload[field]

        if (
            not isinstance(value, (int, float))
            or isinstance(value, bool)
            or not math.isfinite(value)
        ):
            return False, f"Invalid numeric value: {field}"

    return True, None
