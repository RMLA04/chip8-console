
from chip8.machine import Machine
from chip8.cpu import CPU

machine = Machine()
cpu = CPU(machine)

# Program:
# 600A = Set V0 to 10
# 6105 = Set V1 to 5
# 801F = Divide V0 by V1, remainder in VF

machine.memory[0x200:0x206] = [
    0x60, 0x0A,
    0x61, 0x05,
    0x80, 0x1F
]

print("TEST 1: Execute three instructions")

executed = cpu.run(max_steps=3)

print("Instructions executed:", executed)
print("V0:", machine.V[0])
print("VF:", machine.V[15])
print("PC:", hex(machine.PC))
print("Cycles:", cpu.cycles)

print(
    "Passed:",
    executed == 3
    and machine.V[0] == 2
    and machine.V[15] == 0
    and machine.PC == 0x206
    and cpu.cycles == 3
)


print("\nTEST 2: DXYN cycle counting")

machine.reset()
cpu = CPU(machine)

machine.I = 0x300
machine.memory[0x300] = 0xF0

machine.memory[0x200:0x202] = [0xD0, 0x11]

cpu.step()

# Team G: DXYN costs 1 + 2 cycles per row, so 1 row = 3 cycles
print("Cycles:", cpu.cycles, "(expected 3)")
print("Passed:", cpu.cycles == 3)


print("\nTEST 3: FX0A pauses execution")

machine.reset()
cpu = CPU(machine)

# FX0A: Wait for key in V0
# 610A: Set V1 = 10
machine.memory[0x200:0x204] = [
    0xF0, 0x0A,
    0x61, 0x0A
]

executed = cpu.run(max_steps=2)

print("Instructions executed:", executed)
print("Waiting for key:", cpu.waiting_for_key)
print("PC:", hex(machine.PC))

print(
    "Passed:",
    executed == 1
    and cpu.waiting_for_key
    and machine.PC == 0x202
)

# Press and release key 5 (FX0A continues on release)
cpu.set_key(5, True)
cpu.set_key(5, False)

# Continue with the next instruction
executed = cpu.run(max_steps=1)

print("V0:", machine.V[0])
print("V1:", machine.V[1])
print("Instructions executed after key:", executed)

print(
    "Passed:",
    machine.V[0] == 5
    and machine.V[1] == 10
)

print("\nCPU loop tests completed!")

