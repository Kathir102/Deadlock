"""
=============================================================
  DEADLOCK DETECTION AND RECOVERY SIMULATOR
  Operating Systems Mini Project — Undergraduate Level
=============================================================

AIM:
    To simulate deadlock detection and recovery in an operating
    system using Resource Allocation and Request matrices,
    a Wait-For Graph (WFG), and DFS-based cycle detection.

ALGORITHM:
    1. Accept number of processes (P) and resources (R).
    2. Input the Allocation matrix [P x R].
    3. Input the Request matrix [P x R].
    4. Build Wait-For Graph:
         Pi → Pj  if Pi requests a resource currently held by Pj
    5. Run DFS on WFG to detect back-edges (cycles).
    6. Collect all processes involved in cycles → deadlocked set.
    7. Recovery A — Process Termination:
         Terminate one deadlocked process at a time and recheck.
    8. Recovery B — Resource Preemption:
         Forcibly release resources of a deadlocked process.
    9. Repeat until no deadlock remains.

OUTPUT FORMAT:
    Step-by-step console output showing:
    • Matrices, WFG edges, DFS traversal, detected deadlock,
      and recovery actions performed.

CONCLUSION:
    The simulator illustrates how an OS detects and resolves
    deadlocks using graph-based algorithms and recovery policies.
=============================================================
"""

# ─── UTILITY ──────────────────────────────────────────────

def separator(char='═', width=54):
    print(char * width)

def print_matrix(name, matrix, processes, resources):
    """Pretty-print a 2D matrix with row/column labels."""
    print(f"\n  {name} MATRIX:")
    header = "         " + "  ".join(f"R{j}" for j in range(resources))
    print(header)
    for i in processes:
        row = "  ".join(f" {matrix[i][j]}" for j in range(resources))
        print(f"  P{i}   [ {row} ]")
    print()

# ─── WAIT-FOR GRAPH ───────────────────────────────────────

def build_wfg(alloc, req, processes, resources):
    """
    Build Wait-For Graph edges.
    Pi → Pj  if Pi requests at least one resource that Pj currently holds.
    """
    edges = []
    for i in processes:
        for j in processes:
            if i == j:
                continue
            # Check if any resource requested by Pi is held by Pj
            for k in range(resources):
                if req[i][k] > 0 and alloc[j][k] > 0:
                    if (i, j) not in edges:
                        edges.append((i, j))
                    break  # one matching resource is enough for an edge
    return edges

# ─── CYCLE DETECTION (DFS) ────────────────────────────────

def detect_cycles(edges, processes):
    """
    Detect cycles in the WFG using DFS.
    Uses three-color marking: WHITE (unvisited), GRAY (in stack), BLACK (done).
    Returns a set of process IDs involved in any cycle.
    """
    # Build adjacency list
    adj = {p: [] for p in processes}
    for (u, v) in edges:
        adj[u].append(v)

    WHITE, GRAY, BLACK = 0, 1, 2
    color = {p: WHITE for p in processes}
    cycle_nodes = set()

    def dfs(u, path):
        color[u] = GRAY
        path.append(u)
        print(f"    DFS visiting P{u}  |  stack: {[f'P{x}' for x in path]}")

        for v in adj[u]:
            if color[v] == GRAY:
                # Back-edge found → cycle!
                cycle_start = path.index(v)
                cycle = path[cycle_start:]
                print(f"    ↺  Back-edge P{u}→P{v}  |  Cycle: {[f'P{x}' for x in cycle]}")
                for node in cycle:
                    cycle_nodes.add(node)
            elif color[v] == WHITE:
                dfs(v, path)

        path.pop()
        color[u] = BLACK

    for p in processes:
        if color[p] == WHITE:
            dfs(p, [])

    return cycle_nodes

# ─── RECOVERY A: PROCESS TERMINATION ──────────────────────

def recover_terminate(alloc, req, deadlocked, terminated, resources):
    """
    Terminate the lowest-index deadlocked process.
    Releases all its resources and marks it as terminated.
    """
    victim = sorted(deadlocked)[0]
    print(f"\n  ► Selecting victim for termination: P{victim}")
    print(f"    Resources held by P{victim}: {alloc[victim]}")
    print(f"    Resources requested by P{victim}: {req[victim]}")

    # Release all resources
    for k in range(resources):
        alloc[victim][k] = 0
        req[victim][k]   = 0

    terminated.append(victim)
    print(f"    ✔ P{victim} terminated. All its resources have been released.")
    return terminated

# ─── RECOVERY B: RESOURCE PREEMPTION ──────────────────────

def recover_preempt(alloc, req, deadlocked, terminated, processes, resources):
    """
    Preempt (forcibly take) all resources from the lowest-index deadlocked process.
    Released resources may unblock other waiting processes.
    """
    victim = sorted(deadlocked)[0]
    print(f"\n  ► Selecting process for preemption: P{victim}")
    released = list(alloc[victim])
    print(f"    Resources being preempted: {released}")

    # Release the victim's resources
    for k in range(resources):
        alloc[victim][k] = 0
        req[victim][k]   = 0

    # Check if any waiting process can now be satisfied
    active = [p for p in processes if p not in terminated and p != victim]
    unblocked = []
    for i in active:
        can_satisfy = all(req[i][k] <= released[k] for k in range(resources))
        if can_satisfy and any(req[i][k] > 0 for k in range(resources)):
            unblocked.append(i)

    if unblocked:
        print(f"    ✔ Preempted resources can unblock: {[f'P{p}' for p in unblocked]}")
    else:
        print("    ℹ  No processes could be immediately unblocked.")

    terminated.append(victim)
    return terminated

# ─── MAIN DETECTION LOOP ──────────────────────────────────

def run_simulation(alloc, req, P, R, recovery_mode):
    """
    Full simulation: detect deadlock, apply recovery, repeat until resolved.
    recovery_mode: 'T' = termination, 'P' = preemption
    """
    processes = list(range(P))
    terminated = []
    iteration = 0

    while True:
        iteration += 1
        separator()
        print(f"  DEADLOCK DETECTION — ITERATION {iteration}")
        separator()

        active = [p for p in processes if p not in terminated]

        if not active:
            print("\n  All processes have been terminated.")
            break

        print(f"\n▸ STEP 1: Active processes: {[f'P{p}' for p in active]}")
        if terminated:
            print(f"          Terminated so far: {[f'P{p}' for p in terminated]}")

        # Print current matrices
        print("\n▸ STEP 2: Current Allocation & Request matrices:")
        print_matrix("ALLOCATION", alloc, active, R)
        print_matrix("REQUEST",    req,   active, R)

        # Build WFG
        print("▸ STEP 3: Building Wait-For Graph...")
        edges = build_wfg(alloc, req, active, R)
        if not edges:
            print("  (No edges — no process is waiting for another)")
        else:
            for (u, v) in edges:
                print(f"  P{u} ──waits──► P{v}")

        # Detect cycles
        print("\n▸ STEP 4: Running DFS cycle detection...")
        deadlocked = detect_cycles(edges, active)

        if not deadlocked:
            print("\n✔ NO DEADLOCK — System is in a safe state.\n")
            separator()
            break

        print(f"\n✘ DEADLOCK DETECTED!")
        print(f"  Deadlocked processes: {sorted([f'P{p}' for p in deadlocked])}")

        # Apply recovery
        if recovery_mode == 'T':
            separator('─')
            print("  RECOVERY: PROCESS TERMINATION")
            separator('─')
            terminated = recover_terminate(alloc, req, deadlocked, terminated, R)
        else:
            separator('─')
            print("  RECOVERY: RESOURCE PREEMPTION")
            separator('─')
            terminated = recover_preempt(alloc, req, deadlocked, terminated, processes, R)

    print("\n  ✔ Simulation complete.")
    if terminated:
        print(f"  Processes terminated/preempted: {[f'P{p}' for p in terminated]}")
    separator()

# ─── INPUT HELPERS ────────────────────────────────────────

def input_matrix(name, P, R):
    """Prompt the user to enter a P x R matrix row by row."""
    print(f"\n  Enter {name} matrix ({P} processes × {R} resources):")
    print(f"  (Enter {R} space-separated integers per row)\n")
    matrix = []
    for i in range(P):
        while True:
            try:
                row = list(map(int, input(f"  P{i}: ").split()))
                if len(row) != R or any(v < 0 for v in row):
                    raise ValueError
                matrix.append(row)
                break
            except ValueError:
                print(f"  ✘ Enter exactly {R} non-negative integers.")
    return matrix

# ─── SAMPLE DATA ──────────────────────────────────────────

def use_sample_data():
    """
    Classic deadlock scenario:
      P0 holds R0, requests R1
      P1 holds R1, requests R2
      P2 holds R2, requests R0   → cycle P0→P1→P2→P0
      P3 holds nothing, requests R0 and R1 (safe)
    """
    P, R = 4, 3
    alloc = [
        [1, 0, 0],   # P0 holds R0
        [0, 1, 0],   # P1 holds R1
        [0, 0, 1],   # P2 holds R2
        [0, 0, 0],   # P3 holds nothing
    ]
    req = [
        [0, 1, 0],   # P0 wants R1  (held by P1)
        [0, 0, 1],   # P1 wants R2  (held by P2)
        [1, 0, 0],   # P2 wants R0  (held by P0) ← closes the cycle
        [1, 1, 0],   # P3 wants R0, R1 (but not in cycle)
    ]
    return alloc, req, P, R

# ─── ENTRY POINT ──────────────────────────────────────────

def main():
    separator('═')
    print("  DEADLOCK DETECTION AND RECOVERY SIMULATOR")
    print("  Operating Systems Mini Project")
    separator('═')

    print("\nUse sample data? (y = yes, n = enter manually): ", end='')
    use_sample = input().strip().lower()

    if use_sample == 'y':
        alloc, req, P, R = use_sample_data()
        print(f"\n  Sample loaded: {P} processes, {R} resources")
        print("  Classic deadlock: P0 → P1 → P2 → P0")
    else:
        print()
        while True:
            try:
                P = int(input("  Number of processes (2–8): "))
                R = int(input("  Number of resources  (1–6): "))
                if 2 <= P <= 8 and 1 <= R <= 6:
                    break
                print("  ✘ P: 2–8, R: 1–6")
            except ValueError:
                print("  ✘ Enter integers only.")

        alloc = input_matrix("ALLOCATION", P, R)
        req   = input_matrix("REQUEST",    P, R)

    print("\n  Recovery method:")
    print("  [T] Process Termination — abort one process at a time")
    print("  [P] Resource Preemption — release resources forcibly")
    print("  Choice (T/P): ", end='')
    mode = input().strip().upper()
    if mode not in ('T', 'P'):
        print("  Invalid choice. Defaulting to Termination.")
        mode = 'T'

    print()
    run_simulation(alloc, req, P, R, mode)

# ─── SAMPLE OUTPUT ────────────────────────────────────────
"""
SAMPLE OUTPUT (Process Termination mode):
══════════════════════════════════════════════════════
  DEADLOCK DETECTION — ITERATION 1
══════════════════════════════════════════════════════

▸ STEP 1: Active processes: ['P0', 'P1', 'P2', 'P3']

▸ STEP 2: Current Allocation & Request matrices:
  ALLOCATION MATRIX:
            R0   R1   R2
  P0   [  1   0   0 ]
  P1   [  0   1   0 ]
  P2   [  0   0   1 ]
  P3   [  0   0   0 ]

  REQUEST MATRIX:
            R0   R1   R2
  P0   [  0   1   0 ]
  P1   [  0   0   1 ]
  P2   [  1   0   0 ]
  P3   [  1   1   0 ]

▸ STEP 3: Building Wait-For Graph...
  P0 ──waits──► P1
  P1 ──waits──► P2
  P2 ──waits──► P0
  P3 ──waits──► P0
  P3 ──waits──► P1

▸ STEP 4: Running DFS cycle detection...
    DFS visiting P0  |  stack: ['P0']
    DFS visiting P1  |  stack: ['P0', 'P1']
    DFS visiting P2  |  stack: ['P0', 'P1', 'P2']
    ↺  Back-edge P2→P0  |  Cycle: ['P0', 'P1', 'P2']
    ...

✘ DEADLOCK DETECTED!
  Deadlocked processes: ['P0', 'P1', 'P2']

──────────────────────────────────────────────────────
  RECOVERY: PROCESS TERMINATION
──────────────────────────────────────────────────────
  ► Selecting victim for termination: P0
    Resources held by P0: [1, 0, 0]
    Resources requested by P0: [0, 1, 0]
    ✔ P0 terminated. All its resources have been released.

  ... (iteration 2) ...

✔ NO DEADLOCK — System is in a safe state.
══════════════════════════════════════════════════════
"""

if __name__ == '__main__':
    main()
