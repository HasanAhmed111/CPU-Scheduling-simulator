from process import Process
from collections import deque


# ================= PROCESS GENERATION =================
def generate_processes(n):
    processes = []
    for i in range(n):
        p = Process(
            pid=i + 1,
            arrival=i,                # staggered arrival
            burst=(i % 7) + 2,         # burst 2–8
            priority=(i % 3) + 1       # priority 1–3
        )
        processes.append(p)
    return processes


# ================= FCFS =================
def fcfs(processes):
    time = 0
    timeline = []

    for p in processes:
        if time < p.arrival:
            time = p.arrival

        p.start = time
        p.response = p.start - p.arrival

        run = p.burst
        p.remaining = 0

        time += run
        p.finish = time

        timeline.append((p, run))

    return timeline


def sjf(processes):
    time = 0
    completed = []
    timeline = []

    while len(completed) < len(processes):
        ready = [p for p in processes if p.arrival <= time and p not in completed]

        if not ready:
            time += 1
            continue

        p = min(ready, key=lambda x: x.burst)

        p.start = time
        p.response = time - p.arrival

        run = p.burst
        p.remaining = 0

        time += run
        p.finish = time

        completed.append(p)
        timeline.append((p, run))

    return timeline


# ================= PRIORITY (NON-PREEMPTIVE) =================
def priority(processes):
    time = 0
    completed = []
    timeline = []

    while len(completed) < len(processes):
        ready = [p for p in processes if p.arrival <= time and p not in completed]

        if not ready:
            time += 1
            continue

        p = min(ready, key=lambda x: x.priority)

        p.start = time
        p.response = time - p.arrival

        run = p.burst
        p.remaining = 0

        time += run
        p.finish = time

        completed.append(p)
        timeline.append((p, run))

    return timeline


# ================= ROUND ROBIN =================
def round_robin(processes, tq):
    time = 0
    timeline = []
    q = deque()

    processes = sorted(processes, key=lambda p: p.arrival)
    i = 0

    while q or i < len(processes):
        # Add arrived processes
        while i < len(processes) and processes[i].arrival <= time:
            q.append(processes[i])
            i += 1

        if not q:
            time += 1
            continue

        p = q.popleft()

        if p.start is None:
            p.start = time
            p.response = time - p.arrival

        run = min(tq, p.remaining)
        p.remaining -= run
        time += run

        timeline.append((p, run))

        if p.remaining > 0:
            q.append(p)
        else:
            p.finish = time

    return timeline



# ================= MULTI LEVEL QUEUE =================
def mlq(processes):
    time = 0
    timeline = []

    q1 = deque([p for p in processes if p.priority == 1])
    q2 = deque([p for p in processes if p.priority != 1])

    # Queue 1 → Round Robin (tq=2)
    while q1:
        p = q1.popleft()

        if p.start is None:
            p.start = time
            p.response = time - p.arrival

        run = min(2, p.remaining)
        p.remaining -= run

        timeline.append((p, run))
        time += run

        if p.remaining > 0:
            q1.append(p)
        else:
            p.finish = time

    # Queue 2 → FCFS
    for p in q2:
        if p.start is None:
            p.start = time
            p.response = time - p.arrival

        run = p.remaining
        p.remaining = 0

        timeline.append((p, run))
        time += run
        p.finish = time

    return timeline
