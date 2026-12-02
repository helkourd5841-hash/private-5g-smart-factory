
import unittest

from queue_manager import QueueManager


class TestQueueManager(unittest.TestCase):

    def setUp(self):
        self.qm = QueueManager()

    def test_robot_priority(self):
        self.qm.add_message("SLICE_IOT", "IoT-1")
        self.qm.add_message("SLICE_ROBOT", "AGV-1")

        self.assertEqual(
            self.qm.get_next_message(),
            "AGV-1"
        )

        self.assertEqual(
            self.qm.get_next_message(),
            "IoT-1"
        )

    def test_fifo_order(self):
        self.qm.add_message("SLICE_ROBOT", "AGV-1")
        self.qm.add_message("SLICE_ROBOT", "AGV-2")
        self.qm.add_message("SLICE_ROBOT", "AGV-3")

        self.assertEqual(self.qm.get_next_message(), "AGV-1")
        self.assertEqual(self.qm.get_next_message(), "AGV-2")
        self.assertEqual(self.qm.get_next_message(), "AGV-3")

    def test_priority_with_multiple_messages(self):
        self.qm.add_message("SLICE_IOT", "IoT-1")
        self.qm.add_message("SLICE_IOT", "IoT-2")
        self.qm.add_message("SLICE_ROBOT", "AGV-1")
        self.qm.add_message("SLICE_ROBOT", "AGV-2")

        expected = [
            "AGV-1",
            "AGV-2",
            "IoT-1",
            "IoT-2"
        ]

        actual = [
            self.qm.get_next_message()
            for _ in range(4)
        ]

        self.assertEqual(actual, expected)

    def test_empty_queue(self):
        self.assertTrue(self.qm.is_empty())
        self.assertIsNone(self.qm.get_next_message())


if __name__ == "__main__":
    unittest.main()
