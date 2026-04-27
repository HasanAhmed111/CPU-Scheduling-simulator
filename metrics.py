def compute(processes):
    for p in processes:
        p.turnaround = p.finish - p.arrival
        p.waiting = p.turnaround - p.burst

    n = len(processes)

    avg_wait = sum(p.waiting for p in processes) / n
    avg_turn = sum(p.turnaround for p in processes) / n
    avg_resp = sum(p.response for p in processes) / n

    total_time = max(p.finish for p in processes)
    busy_time = sum(p.burst for p in processes)

    cpu_util = (busy_time / total_time) * 100
    throughput = n / total_time

    return {
        "avg_wait": avg_wait,
        "avg_turn": avg_turn,
        "avg_resp": avg_resp,
        "cpu_util": cpu_util,
        "throughput": throughput
    }

