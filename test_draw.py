"""Quick test for DXYN: drawing, edge clipping, and the collision flag.

Run from the repo folder (the one that contains the chip8 folder):
    python test_draw.py
"""

from chip8.machine import Machine
from chip8.cpu import draw_sprite


def print_screen(m):
    """Print the 64x32 screen as text: '#' = on, '.' = off."""
    for row in m.display:
        print("".join("#" if p else "." for p in row))
    print()


def count_on(m):
    """Count how many pixels are on."""
    return sum(sum(row) for row in m.display)


m = Machine()

# The font is not loaded yet, so put the character "0" at 0x050 by hand
m.memory[0x050:0x055] = bytes([0xF0, 0x90, 0x90, 0x90, 0xF0])

m.V[0] = 62    # x: near the right edge, so only 2 columns fit
m.V[1] = 5     # y
m.I = 0x050

# ---- Test 1: draw once ----
draw_sprite(m, 0, 1, 5)
print("After first draw:")
print_screen(m)
print("VF =", m.V[0xF], "(expected 0)")
print("Pixels on =", count_on(m), "(expected 7)")
print()

# ---- Test 2: draw again at the same place, so it should erase ----
draw_sprite(m, 0, 1, 5)
print("After second draw:")
print("VF =", m.V[0xF], "(expected 1)")
print("Pixels on =", count_on(m), "(expected 0)")
print()

ok = m.V[0xF] == 1 and count_on(m) == 0
print("PASS" if ok else "FAIL")
