from collections import deque

# Input helpers

def read_int(prompt, minimum=0):
    """Keep asking until the user types a whole number >= minimum."""
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
            if value < minimum:
                print(f"  Please enter a number >= {minimum}.")
                continue
            return value
        except ValueError:
            print("  Invalid input. Please enter a whole number.")


def read_processes():
    """Ask for the number of processes and each one's arrival/burst time.

    Returns a list of dictionaries, one per process:
        {"pid": "P1", "arrival": 0, "burst": 5}
    """
    n = read_int("Enter number of processes: ", minimum=1)
    processes = []
    for i in range(n):
        pid = f"P{i + 1}"
        print(f"\n{pid}:")
        arrival = read_int(f"  Arrival time of {pid}: ", minimum=0)
        burst = read_int(f"  Burst time of {pid}: ", minimum=1)
        processes.append({"pid": pid, "arrival": arrival, "burst": burst})
    return processes


# ----------------------------------------------------------------------
# Scheduling algorithms
# Each algorithm returns:
#   timeline   -> list of (label, start, end) segments for the Gantt chart
#   completion -> dict {pid: completion_time}
# ----------------------------------------------------------------------

def add_segment(timeline, label, start, end):
    """Append a segment to the timeline, merging it with the previous one
    when the same process (or idle period) simply continues running."""
    if timeline and timeline[-1][0] == label and timeline[-1][2] == start:
        timeline[-1] = (label, timeline[-1][1], end)
    else:
        timeline.append((label, start, end))


def fcfs(processes):
    """First Come First Serve (non-preemptive).
    Processes run to completion in order of arrival time
    (ties broken by process order)."""
    order = sorted(processes, key=lambda p: (p["arrival"], int(p["pid"][1:])))
    time = 0
    timeline, completion = [], {}

    for p in order:
        # CPU sits idle if the next process has not arrived yet
        if time < p["arrival"]:
            add_segment(timeline, "IDLE", time, p["arrival"])
            time = p["arrival"]
        # Run the whole burst without interruption
        add_segment(timeline, p["pid"], time, time + p["burst"])
        time += p["burst"]
        completion[p["pid"]] = time

    return timeline, completion


def round_robin(processes, quantum):
    """Round Robin (preemptive).
    Each process runs for at most `quantum` time units, then goes to the
    back of the ready queue if it still has work left.

    Convention: processes that arrive DURING a time slice are added to the
    queue BEFORE the process that was just preempted."""
    order = sorted(processes, key=lambda p: (p["arrival"], int(p["pid"][1:])))
    remaining = {p["pid"]: p["burst"] for p in processes}
    time = 0
    idx = 0                      # index of the next process (in `order`) not yet queued
    queue = deque()
    timeline, completion = [], {}

    def admit_arrivals(up_to):
        """Move every process with arrival <= up_to into the ready queue."""
        nonlocal idx
        while idx < len(order) and order[idx]["arrival"] <= up_to:
            queue.append(order[idx])
            idx += 1

    admit_arrivals(time)

    while len(completion) < len(processes):
        if not queue:
            # Ready queue empty: CPU idles until the next process arrives
            next_arrival = order[idx]["arrival"]
            add_segment(timeline, "IDLE", time, next_arrival)
            time = next_arrival
            admit_arrivals(time)
            continue

        p = queue.popleft()
        run = min(quantum, remaining[p["pid"]])     # run one quantum (or less)
        add_segment(timeline, p["pid"], time, time + run)
        time += run
        remaining[p["pid"]] -= run

        # New arrivals during this slice join the queue first...
        admit_arrivals(time)

        if remaining[p["pid"]] == 0:
            completion[p["pid"]] = time
        else:
            # ...then the preempted process goes to the back of the queue
            queue.append(p)

    return timeline, completion


# ----------------------------------------------------------------------
# Output helpers
# ----------------------------------------------------------------------

def print_gantt_chart(timeline):
    """Draw an ASCII Gantt chart"""
    # Width of each box: wide enough for its label and its start time
    widths = [max(len(label), len(str(start))) + 4 for label, start, _ in timeline]

    border = "+" + "+".join("-" * w for w in widths) + "+"
    labels = "|" + "|".join(label.center(w) for (label, _, _), w in zip(timeline, widths)) + "|"

    # Time markers sit under the left edge of every box, plus the final end time
    times = ""
    for (_, start, _), w in zip(timeline, widths):
        times += str(start).ljust(w + 1)
    times += str(timeline[-1][2])

    print("\nGantt Chart:")
    print(border)
    print(labels)
    print(border)
    print(times)


def print_results(name, processes, timeline, completion):
    """Print the Gantt chart, process table and averages for one algorithm."""
    print("\n" + "=" * 60)
    print(f"  {name}")
    print("=" * 60)

    print_gantt_chart(timeline)

    total_tat = total_wt = 0
    print(f"\n{'Process':<9}{'AT':>5}{'BT':>5}{'CT':>6}{'TAT':>6}{'WT':>6}")
    print("-" * 37)
    for p in processes:
        ct = completion[p["pid"]]
        tat = ct - p["arrival"]          # Turnaround = Completion - Arrival
        wt = tat - p["burst"]            # Waiting    = Turnaround - Burst
        total_tat += tat
        total_wt += wt
        print(f"{p['pid']:<9}{p['arrival']:>5}{p['burst']:>5}{ct:>6}{tat:>6}{wt:>6}")

    n = len(processes)
    print("-" * 37)
    print(f"Average Waiting Time    : {total_wt / n:.2f}")
    print(f"Average Turnaround Time : {total_tat / n:.2f}")


# ----------------------------------------------------------------------
# Main menu
# ----------------------------------------------------------------------

def main():
    print("=" * 60)
    print("  CPU SCHEDULING SIMULATOR")
    print("=" * 60)

    processes = read_processes()

    while True:
        print("\nChoose a scheduling algorithm:")
        print("  1. First Come First Serve (FCFS) [Non-Preemptive]")
        print("  2. Round Robin (RR)              [Preemptive]")
        print("  3. Run BOTH algorithms")
        print("  4. Enter new processes")
        print("  0. Exit")
        choice = input("Enter choice: ").strip()

        if choice == "0":
            print("Goodbye!")
            break
        elif choice == "4":
            processes = read_processes()
            continue
        elif choice not in {"1", "2", "3"}:
            print("  Invalid choice, try again.")
            continue

        # Only ask for the time quantum when Round Robin will run
        quantum = None
        if choice in {"2", "3"}:
            quantum = read_int("Enter time quantum for Round Robin: ", minimum=1)

        if choice in {"1", "3"}:
            print_results("FIRST COME FIRST SERVE (Non-Preemptive)",
                          processes, *fcfs(processes))
        if choice in {"2", "3"}:
            print_results(f"ROUND ROBIN (Preemptive, Quantum = {quantum})",
                          processes, *round_robin(processes, quantum))

if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram terminated.")
