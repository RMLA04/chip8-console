
from chip8.machine import Machine
from chip8.cpu import CPU


machine = Machine()
cpu = CPU(machine)

# TEST 1: Normal division
# 20 / 6 = 3 remainder 2
machine.V[0] = 20
machine.V[1] = 6

cpu.execute(0x801F)

print("TEST 1: Normal division")
print("VX:", machine.V[0], "(expected 3)")
print("VF:", machine.V[15], "(expected 2)")
print("Passed:", machine.V[0] == 3 and machine.V[15] == 2)


# TEST 2: Exact division
# 20 / 5 = 4 remainder 0
machine.V[2] = 20
machine.V[3] = 5

cpu.execute(0x823F)

print("\nTEST 2: Exact division")
print("VX:", machine.V[2], "(expected 4)")
print("VF:", machine.V[15], "(expected 0)")
print("Passed:", machine.V[2] == 4 and machine.V[15] == 0)


# TEST 3: Division by zero
# Both VX and VF must become 255
machine.V[4] = 20
machine.V[5] = 0

cpu.execute(0x845F)

print("\nTEST 3: Division by zero")
print("VX:", machine.V[4], "(expected 255)")
print("VF:", machine.V[15], "(expected 255)")
print(
    "Passed:",
    machine.V[4] == 0xFF and machine.V[15] == 0xFF
)


print("\nAll 8XYF tests completed!")
