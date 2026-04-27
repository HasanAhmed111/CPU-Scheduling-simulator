class Process:
    def __init__(self, pid, arrival, burst, priority):
        self.pid = pid
        self.arrival = arrival
        self.burst = burst
        self.remaining = burst
        self.priority = priority

        self.start = None
        self.finish = None
        self.response = None
        self.waiting = 0
        self.turnaround = 0

    @property
    def color(self):
        if self.burst <= 3:
            return "light green"
        elif self.burst <= 6:
            return "yellow"
        return "red"
