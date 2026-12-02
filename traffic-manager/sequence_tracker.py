
class SequenceTracker:
    def __init__(self):
        self.last_sequences = {}

    def check_sequence(self, device_id, seq):
        previous_seq = self.last_sequences.get(device_id)

        if previous_seq is None:
            self.last_sequences[device_id] = seq
            return "FIRST_MESSAGE", 0

        if seq == previous_seq:
            return "DUPLICATE", 0

        if seq < previous_seq:
            return "OUT_OF_ORDER", 0

        missing = seq - previous_seq - 1

        self.last_sequences[device_id] = seq

        if missing > 0:
            return "MISSING_MESSAGES", missing

        return "NORMAL", 0
