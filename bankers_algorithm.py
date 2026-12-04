"""
Banker's Algorithm (Deadlock Avoidance)
=======================================
Checks whether a system is in a SAFE or UNSAFE state.

Inputs (from the console):
  - Number of processes (n) and number of resource types (m)
  - Allocation matrix  (n x m): resources currently held by each process
  - Maximum matrix     (n x m): maximum demand of each process
  - Available vector   (m)    : free instances of each resource

Logic (Safety Algorithm):
  1. Need[i][j] = Max[i][j] - Allocation[i][j]
  2. Work = Available, Finish[i] = False for all i
  3. Find a process i with Finish[i] == False and Need[i] <= Work.
     If found: pretend it runs to completion and releases its resources:
         Work = Work + Allocation[i], Finish[i] = True,
         append Pi to the safe sequence, and repeat step 3.
  4. If every Finish[i] is True the system is SAFE; otherwise it is UNSAFE.
"""

import sys


# ----------------------------------------------------------------------
# Input helpers
# ----------------------------------------------------------------------

def read_int(prompt, minimum=0):
    """Keep asking until the user types a whole number >= minimum."""
    while True:
        try:
            value = int(input(prompt).strip())
            if value < minimum:
                print(f"  Please enter a number >= {minimum}.")
                continue
            return value
        except ValueError:
            print("  Invalid input. Please enter a whole number.")


def read_row(prompt, length):
    """Read one row of `length` non-negative integers separated by spaces."""
    while True:
        parts = input(prompt).split()
        if len(parts) != length:
            print(f"  Please enter exactly {length} numbers separated by spaces.")
            continue
        try:
            row = [int(x) for x in parts]
        except ValueError:
            print("  Only whole numbers are allowed.")
            continue
        if any(x < 0 for x in row):
            print("  Values cannot be negative.")
            continue
        return row


def read_matrix(name, n, m):
    """Read an n x m matrix, one process (row) at a time."""
    print(f"\nEnter the {name} matrix ({m} values per row):")
    return [read_row(f"  P{i}: ", m) for i in range(n)]


# ----------------------------------------------------------------------
# Banker's Algorithm
# ----------------------------------------------------------------------

def calculate_need(allocation, maximum):
    """Need = Max - Allocation (what each process may still request)."""
    return [[mx - al for mx, al in zip(max_row, alloc_row)]
            for max_row, alloc_row in zip(maximum, allocation)]


def is_safe(allocation, need, available, verbose=True):
    """Run the safety algorithm.

    Returns (safe, safe_sequence). With verbose=True every step is printed
    so the user can follow how the safe sequence is built."""
    n = len(allocation)
    m = len(available)
    work = list(available)        # resources currently free
    finish = [False] * n          # has process i been able to finish?
    sequence = []

    if verbose:
        print("\nSafety check steps:")

    # Keep scanning the processes until no new process can finish
    progress = True
    while progress:
        progress = False
        for i in range(n):
            if finish[i]:
                continue
            # Can Pi's remaining need be satisfied with what is free now?
            if all(need[i][j] <= work[j] for j in range(m)):
                old_work = list(work)
                # Pi finishes and releases everything it holds
                work = [work[j] + allocation[i][j] for j in range(m)]
                finish[i] = True
                sequence.append(f"P{i}")
                progress = True
                if verbose:
                    print(f"  P{i}: Need {need[i]} <= Work {old_work} -> runs, "
                          f"releases {allocation[i]}, new Work = {work}")

    if verbose and not all(finish):
        stuck = [f"P{i}" for i in range(n) if not finish[i]]
        print(f"  No remaining process can be satisfied with Work = {work}.")
        print(f"  Stuck processes: {', '.join(stuck)}")

    return all(finish), sequence


# ----------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------

def main():
    print("=" * 60)
    print("  BANKER'S ALGORITHM - SAFE STATE CHECKER")
    print("=" * 60)

    n = read_int("Enter number of processes: ", minimum=1)
    m = read_int("Enter number of resources: ", minimum=1)

    allocation = read_matrix("Allocation", n, m)

    # A process can never hold more than its declared maximum
    while True:
        maximum = read_matrix("Maximum", n, m)
        bad = [i for i in range(n)
               if any(maximum[i][j] < allocation[i][j] for j in range(m))]
        if not bad:
            break
        print("  Error: Max must be >= Allocation for every resource. "
              f"Check rows: {', '.join('P' + str(i) for i in bad)}. Re-enter Max.")

    available = read_row(f"\nEnter Available resources ({m} values): ", m)

    need = calculate_need(allocation, maximum)

    # Show the Need matrix, one process per line, e.g. "P0: [7, 4, 3]"
    print("\nNeed Matrix:")
    for i, row in enumerate(need):
        print(f"P{i}: {row}")

    safe, sequence = is_safe(allocation, need, available, verbose=False)

    print()
    if safe:
        print("System is in a Safe State.")
        print("Safe Sequence: " + " → ".join(sequence))
    else:
        print("System is in an Unsafe State.")
        print("No safe sequence exists.")


if __name__ == "__main__":
    # Make sure the arrow character prints on any console or redirected file
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram terminated.")
