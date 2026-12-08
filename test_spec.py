"""Checks the CPU against the instruction table in the project brief.

Run from the repo folder:
    python test_spec.py
Each line says PASS or FAIL. Fix the CPU until every line passes.
"""

from chip8.machine import Machine
from chip8.cpu import CPU

results = []


def run(opcode, **regs):
    """Make a fresh machine, set registers (e.g. V1=5, VF=3), run one opcode."""
    m = Machine()
    cpu = CPU(m)
    cpu.trace_enabled = False
    for name, value in regs.items():
        if name == "I":
            m.I = value
        else:
            m.V[int(name[1:], 16)] = value
    cpu.execute(opcode)
    return m


def check(name, got, want):
    ok = got == want
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}: got {got}, want {want}")


def safe(name, fn):
    try:
        fn()
    except Exception as e:
        results.append(False)
        print(f"FAIL  {name}: crashed with {e}")


print("--- 8XY1/2/3: VF must be reset to 0 ---")
check("8XY1 VF", run(0x8121, V1=0x0A, V2=0x05, VF=7).V[0xF], 0)
check("8XY2 VF", run(0x8122, V1=0x0A, V2=0x05, VF=7).V[0xF], 0)
check("8XY3 VF", run(0x8123, V1=0x0A, V2=0x05, VF=7).V[0xF], 0)

print("--- 8XY4/5/7: flag written last, so X = F ends with the flag ---")
check("8FY4 (200+100) VF = carry", run(0x8F24, VF=200, V2=100).V[0xF], 1)
check("8FY5 (10-20)  VF = no borrow", run(0x8F25, VF=10, V2=20).V[0xF], 0)
check("8FY7 (20-10)  VF = no borrow", run(0x8F27, VF=10, V2=20).V[0xF], 1)
check("8XY4 normal result", run(0x8124, V1=200, V2=100).V[1], 44)
check("8XY5 normal result", run(0x8125, V1=10, V2=20).V[1], 246)

print("--- 8XY6/8XYE: shift VY, store in VX ---")
m = run(0x8126, V1=0xFF, V2=0b101)
check("8XY6 VX = VY >> 1", m.V[1], 0b10)
check("8XY6 VF = bit shifted out", m.V[0xF], 1)
m = run(0x812E, V1=0x00, V2=0b10000011)
check("8XYE VX = VY << 1", m.V[1], 0b110)
check("8XYE VF = bit shifted out", m.V[0xF], 1)

print("--- DXYN ---")
def dxyn_wrap():
    m = Machine(); cpu = CPU(m); cpu.trace_enabled = False
    m.memory[0x300] = 0x80; m.I = 0x300; m.V[0] = 66; m.V[1] = 33
    cpu.execute(0xD011)
    check("start wraps (66,33) -> (2,1)", m.display[1][2], 1)
safe("DXYN wrap", dxyn_wrap)

def dxyn_vf():
    m = Machine(); cpu = CPU(m); cpu.trace_enabled = False
    m.memory[0x300] = 0x80; m.I = 0x300; m.V[0xF] = 10; m.V[1] = 3
    cpu.execute(0xDF11)          # X is VF: must draw at x = 10, not x = 0
    check("DF.. reads VF before reset", m.display[3][10], 1)
safe("DXYN VF", dxyn_vf)

print("--- BNNN and 0NNN ---")
safe("BNNN", lambda: check("BNNN PC = NNN + V0", run(0xB300, V0=4).PC, 0x304))
safe("0NNN", lambda: check("0NNN ignored (PC unchanged)", run(0x0123).PC, 0x200))

print()
print(f"{sum(results)}/{len(results)} passed")
