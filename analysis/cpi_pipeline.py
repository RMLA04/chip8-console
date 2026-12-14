"""Week 3, Person A: instruction counts, CPI, CPU time and a 5-stage pipeline estimate.

Reads the traces made with  python main.py <rom> --log analysis/<game>.csv
(one line per executed instruction: pc, opcode, reads, writes).

Usage (from the repo folder):
    python analysis/cpi_pipeline.py analysis/br8kout.csv analysis/snake.csv analysis/tank.csv

Prints a results table, and saves:
    analysis/results_cpi.csv      the numbers, for the report
    analysis/instruction_mix.png  instruction groups per game
    analysis/cpi.png              CPI per game, multi-cycle vs pipelined
"""

import csv
import os
import sys

# --- Numbers from the brief and the Team G variant sheet ---------------------
CLOCK_HZ = 1_000_000          # 1 MHz, so one cycle = 1 microsecond
DXYN_COST_PER_ROW = 2         # Team G: DXYN costs 1 + 2N cycles
TAKEN_BRANCH_PENALTY = 2      # pipeline: 2 lost cycles per taken jump or skip
LOAD_USE_STALL = 1            # pipeline: 1 stall when the next instruction uses a loaded register
PIPELINE_STAGES = 5


# --- 1. Classify each opcode -------------------------------------------------
def classify(op):
    """Return (group, kind) for an opcode.

    group: one of the brief's three groups
        "arithmetic/logic"  register-only work, no memory access, no control flow
        "data transfer"     memory and sprite reads/writes: DXYN, FX33, FX55, FX65, 00E0
        "control"           jumps, calls, returns, skips, waiting for a key
    kind: finer label used for the cycle cost
    """
    first = op >> 12
    low = op & 0xFF

    if op == 0x00E0:
        return "data transfer", "clear"          # writes the whole display
    if op == 0x00EE:
        return "control", "return"
    if first == 0x0:
        return "arithmetic/logic", "ignored"     # 0NNN does nothing
    if first in (0x1, 0xB):
        return "control", "jump"
    if first == 0x2:
        return "control", "call"
    if first in (0x3, 0x4, 0x5, 0x9):
        return "control", "skip"
    if first == 0xD:
        return "data transfer", "draw"
    if first == 0xE:
        return "control", "skip"                 # EX9E / EXA1 skip on a key
    if first == 0xF:
        if low == 0x0A:
            return "control", "wait key"
        if low in (0x33, 0x55, 0x65):
            return "data transfer", "memory"
    # 6XNN, 7XNN, 8XYN, ANNN, CXNN, FX07, FX15, FX18, FX1E, FX29
    return "arithmetic/logic", "alu"


def cycles(op, kind):
    """Cycle cost of one instruction on the multi-cycle (non-pipelined) CPU."""
    x = (op >> 8) & 0xF
    if kind in ("jump", "skip"):
        return 2
    if kind in ("call", "return"):
        return 3
    if kind == "memory":
        low = op & 0xFF
        nbytes = 3 if low == 0x33 else x + 1     # FX33 writes 3 bytes, FX55/FX65 X+1
        return 1 + nbytes
    if kind == "draw":
        return 1 + DXYN_COST_PER_ROW * (op & 0xF)
    return 1                                     # arithmetic/logic, clear, wait key


# --- 2. Registers, for the load-use stall -----------------------------------
def registers_loaded(op):
    """Registers an instruction loads FROM MEMORY. Only FX65 does this in CHIP-8."""
    if op & 0xF0FF == 0xF065:
        return set(range(((op >> 8) & 0xF) + 1))
    return set()


def registers_used(op):
    """Registers an instruction reads as inputs."""
    first, x, y, n = op >> 12, (op >> 8) & 0xF, (op >> 4) & 0xF, op & 0xF
    low = op & 0xFF
    if first in (0x3, 0x4, 0x7, 0xE):
        return {x}
    if first in (0x5, 0x9, 0xD):
        return {x, y}
    if first == 0x8:
        if n == 0x0:
            return {y}
        if n in (0x6, 0xE):
            return {y}                           # Team brief: shifts read VY
        return {x, y}
    if first == 0xB:
        return {0}
    if first == 0xF:
        if low in (0x15, 0x18, 0x1E, 0x29, 0x33):
            return {x}
        if low == 0x55:
            return set(range(x + 1))
    return set()


# --- 3. Analyse one trace ----------------------------------------------------
def analyse(path):
    with open(path, newline="") as f:
        rows = [(int(r["pc"], 16), int(r["opcode"], 16)) for r in csv.DictReader(f)]

    groups = {"arithmetic/logic": 0, "data transfer": 0, "control": 0}
    total_cycles = 0
    taken = 0
    load_use = 0
    previous_loaded = set()

    for i, (pc, op) in enumerate(rows):
        group, kind = classify(op)
        groups[group] += 1
        total_cycles += cycles(op, kind)

        # Taken jump or skip: the next instruction is not at PC + 2
        if group == "control" and kind != "wait key" and i + 1 < len(rows):
            if rows[i + 1][0] != pc + 2:
                taken += 1

        # Load-use: this instruction reads a register the previous one loaded
        if registers_used(op) & previous_loaded:
            load_use += 1
        previous_loaded = registers_loaded(op)

    ic = len(rows)
    cpi = total_cycles / ic
    cpu_time = ic * cpi / CLOCK_HZ

    # Ideal pipeline: 1 instruction finishes per cycle after the pipe fills
    pipe_cycles = (PIPELINE_STAGES - 1) + ic \
        + TAKEN_BRANCH_PENALTY * taken + LOAD_USE_STALL * load_use
    pipe_cpi = pipe_cycles / ic

    return {
        "game": os.path.splitext(os.path.basename(path))[0],
        "IC": ic,
        "arithmetic/logic": groups["arithmetic/logic"],
        "data transfer": groups["data transfer"],
        "control": groups["control"],
        "cycles": total_cycles,
        "CPI": cpi,
        "CPU time (s)": cpu_time,
        "taken jumps/skips": taken,
        "load-use stalls": load_use,
        "pipeline cycles": pipe_cycles,
        "pipeline CPI": pipe_cpi,
        "speedup": total_cycles / pipe_cycles,
    }


# --- 4. Output ---------------------------------------------------------------
def print_table(results):
    print(f"{'game':10} {'IC':>8} {'ALU%':>6} {'data%':>6} {'ctrl%':>6} "
          f"{'CPI':>6} {'CPU s':>7} {'taken':>7} {'stalls':>6} {'pipeCPI':>8} {'speedup':>7}")
    for r in results:
        ic = r["IC"]
        print(f"{r['game']:10} {ic:8d} "
              f"{100 * r['arithmetic/logic'] / ic:6.1f} {100 * r['data transfer'] / ic:6.1f} "
              f"{100 * r['control'] / ic:6.1f} {r['CPI']:6.2f} {r['CPU time (s)']:7.3f} "
              f"{r['taken jumps/skips']:7d} {r['load-use stalls']:6d} "
              f"{r['pipeline CPI']:8.2f} {r['speedup']:7.2f}")


def save_csv(results, out_dir):
    path = os.path.join(out_dir, "results_cpi.csv")
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        w.writeheader()
        for r in results:
            w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
    print("saved", path)


def save_charts(results, out_dir):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed: pip install matplotlib  (charts skipped)")
        return

    plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.edgecolor": "#9c9c9c"})
    colors = ["#257de0", "#f47230", "#00b894"]   # blue, orange, aqua
    games = [r["game"] for r in results]

    # Chart 1: instruction mix, stacked percentage bars with labels
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    bottoms = [0] * len(results)
    for group, color in zip(["arithmetic/logic", "data transfer", "control"], colors):
        shares = [100 * r[group] / r["IC"] for r in results]
        bars = ax.bar(games, shares, bottom=bottoms, color=color, label=group,
                      width=0.55, edgecolor="white", linewidth=2)
        for bar, s, b in zip(bars, shares, bottoms):
            if s >= 6:
                ax.text(bar.get_x() + bar.get_width() / 2, b + s / 2, f"{s:.0f}%",
                        ha="center", va="center", color="white", fontsize=9)
        bottoms = [b + s for b, s in zip(bottoms, shares)]
    ax.set_ylabel("share of instructions (%)")
    ax.set_ylim(0, 100)
    ax.set_title("Instruction mix (2 minutes of play)", loc="left")
    ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.1))
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "instruction_mix.png"), dpi=150)
    plt.close(fig)

    # Chart 2: CPI, multi-cycle vs pipelined, grouped bars with values
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    width = 0.3
    xs = range(len(results))
    for offset, key, label, color in [(-width / 2, "CPI", "multi-cycle", colors[0]),
                                      (width / 2, "pipeline CPI", "5-stage pipeline", colors[1])]:
        vals = [r[key] for r in results]
        bars = ax.bar([x + offset for x in xs], vals, width=width, color=color,
                      label=label, edgecolor="white", linewidth=2)
        for bar, v in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2, v, f"{v:.2f}",
                    ha="center", va="bottom", fontsize=9)
    ax.set_xticks(list(xs))
    ax.set_xticklabels(games)
    ax.set_ylabel("cycles per instruction")
    ax.set_title("CPI per game", loc="left")
    ax.legend(frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.1))
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "cpi.png"), dpi=150)
    plt.close(fig)
    print("saved", os.path.join(out_dir, "instruction_mix.png"), "and cpi.png")


def main():
    paths = sys.argv[1:]
    if not paths:
        print(__doc__)
        sys.exit(1)
    results = [analyse(p) for p in paths]
    print_table(results)
    out_dir = os.path.dirname(os.path.abspath(__file__))
    save_csv(results, out_dir)
    save_charts(results, out_dir)


if __name__ == "__main__":
    main()
