# OS Lab: CPU Scheduling and Banker's Algorithm

Two Python console programs:

| File | What it does |
|------|--------------|
| `cpu_scheduling.py` | Simulates CPU scheduling and prints a Gantt chart, a per-process table, the Average Waiting Time and the Average Turnaround Time |
| `bankers_algorithm.py` | Runs Banker's safety algorithm, says whether the system is in a SAFE or UNSAFE state, and prints the safe sequence |

## Requirements

- Python 3.6 or newer
- No extra packages (standard library only)

## How to run

Open a terminal in this folder, then run:

```bash
python cpu_scheduling.py
python bankers_algorithm.py
```

(Use `python3` instead of `python` on macOS/Linux if needed.)

### CPU Scheduling

1. Enter the number of processes.
2. For each process, enter its **arrival time** and **burst time**.
3. Pick an algorithm from the menu:

   | Option | Algorithm | Type |
   |--------|-----------|------|
   | 1 | First Come First Serve (FCFS) | Non-preemptive |
   | 2 | Shortest Job First (SJF) | Non-preemptive |
   | 3 | Round Robin (RR) | Preemptive (asks for the **time quantum**) |
   | 4 | Shortest Remaining Time First (SRTF) | Preemptive |
   | 5 | Run all four | |
   | 6 | Enter a new set of processes | |
   | 0 | Exit | |

Formulas:

- Turnaround Time = Completion Time − Arrival Time
- Waiting Time = Turnaround Time − Burst Time

Notes:

- When the CPU has nothing to run, the Gantt chart shows an `IDLE` block.
- Ties are broken by earlier arrival time, then by lower process number.
- Round Robin: a process that arrives during a time slice joins the ready queue before the process that was just preempted.

### Banker's Algorithm

1. Enter the number of processes and the number of resource types.
2. Enter the **Allocation** matrix, one row per process, with the values separated by spaces (e.g. `0 1 0`).
3. Enter the **Maximum** matrix the same way.
4. Enter the **Available** resources (e.g. `3 3 2`).

The program then prints the Need matrix (Need = Max − Allocation), says whether the system is in a Safe or Unsafe State, and shows the safe sequence if one exists.

## Sample files (`samples/` folder)

| File | Contents |
|------|----------|
| `cpu_scheduling_sample_input.txt` | Sample input for the scheduler, one value per line |
| `cpu_scheduling_sample_output.txt` | Output of all four algorithms for that input (quantum = 2) |
| `bankers_sample_output.txt` | Banker's output for a SAFE example (sequence `P1 → P3 → P4 → P0 → P2`) and an UNSAFE example |

To replay the scheduling sample without typing it in:

```bash
python cpu_scheduling.py < samples/cpu_scheduling_sample_input.txt
```
