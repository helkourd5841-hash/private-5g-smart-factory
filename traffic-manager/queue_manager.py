from queue import Queue


class QueueManager:

    def __init__(self):
        self.robot_queue = Queue()
        self.iot_queue = Queue()

    def add_message(self, slice_id, message):

        if slice_id == "SLICE_ROBOT":
            self.robot_queue.put(message)

        elif slice_id == "SLICE_IOT":
            self.iot_queue.put(message)

    def get_next_message(self):

        # AGV priority
        if not self.robot_queue.empty():
            return self.robot_queue.get()

        # IoT normal priority
        if not self.iot_queue.empty():
            return self.iot_queue.get()

        return None

    def is_empty(self):
        return (
            self.robot_queue.empty()
            and self.iot_queue.empty()
        )
