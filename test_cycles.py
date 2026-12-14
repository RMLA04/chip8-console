"""Checks the cycle cost of each kind of instruction (brief, week 3, Team G).

Run from the repo folder:
    python test_cycles.py
"""

from chip8.machine import Machine
from chip8.cpu import CPU, instruction_cycles

results = []


def check(name, got, want):
    ok = got == want
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}: got {got}, want {want}")


check("6XNN arithmetic/logic", instruction_cycles(0x600A), 1)
check("8XY4 arithmetic/logic", instruction_cycles(0x8124), 1)
check("8XYF arithmetic/logic", instruction_cycles(0x812F), 1)
check("1NNN jump", instruction_cycles(0x1200), 2)
check("BNNN jump", instruction_cycles(0xB200), 2)
check("3XNN skip", instruction_cycles(0x3005), 2)
check("EX9E skip", instruction_cycles(0xE09E), 2)
check("2NNN call", instruction_cycles(0x2300), 3)
check("00EE return", instruction_cycles(0x00EE), 3)
check("FX33 = 1 + 3 bytes", instruction_cycles(0xF033), 4)
check("F255 = 1 + 3 bytes", instruction_cycles(0xF255), 4)
check("FF65 = 1 + 16 bytes", instruction_cycles(0xFF65), 17)
check("D015 = 1 + 2 x 5 rows", instruction_cycles(0xD015), 11)

# The CPU adds them up as it runs: a jump to itself, run twice = 2 + 2
machine = Machine()
cpu = CPU(machine)
machine.memory[0x200:0x202] = [0x12, 0x00]
cpu.step()
cpu.step()
check("cpu.cycles after two jumps", cpu.cycles, 4)

print()
print(f"{sum(results)}/{len(results)} passed")
