"""Quick test for DXYN: drawing, edge clipping, start wrapping and the collision flag.

Run from the repo folder:
    python test_draw.py
"""

from chip8.machine import Machine
from chip8.cpu import CPU
from chip8.loader import load_font


def count_on(m):
    """Count how many pixels are on."""
    return sum(sum(row) for row in m.display)


def new_cpu():
    m = Machine()
    load_font(m.memory)
    cpu = CPU(m)
    cpu.trace_enabled = False
    return m, cpu


all_ok = True


def check(name, got, want):
    global all_ok
    ok = got == want
    all_ok = all_ok and ok
    print(f"{'PASS' if ok else 'FAIL'}  {name}: got {got}, want {want}")


# ---- Test 1: clipping at the right edge ----
# Font "0" at 0x050 drawn at x = 62: only 2 columns fit, so 7 pixels are on
m, cpu = new_cpu()
m.V[0], m.V[1], m.I = 62, 5, 0x050
cpu.execute(0xD015)
check("clip at right edge, pixels on", count_on(m), 7)
check("clip at right edge, VF", m.V[0xF], 0)

# ---- Test 2: drawing again erases it and sets VF ----
cpu.execute(0xD015)
check("erase, pixels on", count_on(m), 0)
check("erase, VF", m.V[0xF], 1)

# ---- Test 3: the starting position wraps (VX = 66 -> x = 2) ----
m, cpu = new_cpu()
m.V[0], m.V[1], m.I = 66, 33, 0x050
cpu.execute(0xD011)                     # one row: 1111 0000
check("start wraps, pixel at (x=2, y=1)", m.display[1][2], 1)

print()
print("ALL PASS" if all_ok else "SOME TESTS FAILED")