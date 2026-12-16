
from queue import Queue


class QueueManager:

    def __init__(self, priority_enabled=True):
        self.priority_enabled = priority_enabled

        if self.priority_enabled:
            self.robot_queue = Queue()
            self.iot_queue = Queue()
        else:
            self.fifo_queue = Queue()

    def add_message(self, slice_id, message):

        if self.priority_enabled:
            if slice_id == "SLICE_ROBOT":
                self.robot_queue.put(message)

            elif slice_id == "SLICE_IOT":
                self.iot_queue.put(message)

        else:
            if slice_id in ("SLICE_ROBOT", "SLICE_IOT"):
                self.fifo_queue.put(message)

    def get_next_message(self):

        if self.priority_enabled:
            # AGV priority
            if not self.robot_queue.empty():
                return self.robot_queue.get()

            # IoT normal priority
            if not self.iot_queue.empty():
                return self.iot_queue.get()

        else:
            # FIFO: first message received, first processed
            if not self.fifo_queue.empty():
                return self.fifo_queue.get()

        return None

    def is_empty(self):

        if self.priority_enabled:
            return (
                self.robot_queue.empty()
                and self.iot_queue.empty()
            )

        return self.fifo_queue.empty()
