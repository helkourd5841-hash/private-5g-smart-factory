
def classify_message(topic):
    """
    Classify an MQTT message according to its topic.
    """

    if topic.startswith("factory/iot/") and topic.endswith("/data"):
        return "SLICE_IOT"

    if topic.startswith("factory/agv/") and topic.endswith("/telemetry"):
        return "SLICE_ROBOT"

    return None
