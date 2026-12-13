"""Compare two signal timing policies against identical one-second arrival traces."""
import argparse
import csv
import random
from collections import deque
from pathlib import Path

LANES = ("North", "East", "South", "West")
MIN_GREEN, MAX_GREEN, MAX_DENSITY, YELLOW = 8, 35, 20, 3
SCENARIOS = {
    "balanced": (.15, .15, .15, .15),
    "commute": (.36, .07, .17, .06),
    "quiet": (.03, .04, .03, .04),
}


def green_time(queue):
    """Discrete version of Faris Ruknuddin's traffic formula, frozen at phase start."""
    fraction = min(queue, MAX_DENSITY) / MAX_DENSITY
    return round(MIN_GREEN + fraction * (MAX_GREEN - MIN_GREEN))


def arrivals(scenario, seconds, seed):
    rng = random.Random(seed)
    return [tuple(int(rng.random() < p) for p in SCENARIOS[scenario])
            for _ in range(seconds)]


def simulate(trace, fixed=None):
    """Serve at most one vehicle per green second, first in first out."""
    if fixed is not None and fixed < 1:
        raise ValueError("Fixed duration must be positive")
    queues = [deque() for _ in LANES]
    active = remaining = 0
    yellow = False
    rows = []
    for tick, counts in enumerate(trace):
        for line, count in zip(queues, counts, strict=True):
            if not isinstance(count, int) or count < 0:
                raise ValueError("Arrivals must be nonnegative integers")
            line.extend([tick] * count)
        if remaining == 0:
            if yellow:
                active = (active + 1) % len(LANES)
                yellow = False
            remaining = fixed or green_time(len(queues[active]))
        lane = queues[active]
        wait = tick - lane.popleft() if lane and not yellow else None
        rows.append(dict(second=tick, lane=LANES[active],
                         phase="yellow" if yellow else "green", arrivals=sum(counts),
                         wait_served=wait, **dict(zip(LANES, map(len, queues)))))
        remaining -= 1
        if remaining == 0 and not yellow:
            yellow, remaining = True, YELLOW
    return rows


def summarize(rows):
    waits = sorted(r["wait_served"] for r in rows if r["wait_served"] is not None)
    totals = [sum(r[name] for name in LANES) for r in rows]
    return dict(served=len(waits), remaining=totals[-1] if totals else 0,
                peak=max(totals, default=0),
                vehicle_seconds=sum(totals),
                p95_wait=waits[(95 * len(waits) - 1) // 100] if waits else None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=SCENARIOS, default="commute")
    parser.add_argument("--seconds", type=int, default=900)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--fixed", type=int, default=20)
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    if min(args.seconds, args.fixed) < 1:
        parser.error("seconds and fixed green duration must be positive")
    trace = arrivals(args.scenario, args.seconds, args.seed)
    print(f"{args.scenario} | {args.seconds}s | seed {args.seed} | {sum(map(sum, trace))} arrivals")
    records = []
    for name, duration in [("fixed", args.fixed), ("adaptive", None)]:
        rows = simulate(trace, duration)
        records.extend(dict(policy=name, **row) for row in rows)
        print(name, summarize(rows))
    if args.csv:
        with args.csv.open("x", newline="", encoding="utf-8") as out:
            writer = csv.DictWriter(out, fieldnames=records[0])
            writer.writeheader()
            writer.writerows(records)


if __name__ == "__main__":
    main()
