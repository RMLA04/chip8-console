
from chip8.machine import Machine
from chip8.cpu import CPU

# Test EX9E: Skip if key is pressed
machine = Machine()
cpu = CPU(machine)

machine.V[0] = 5
machine.keys[5] = 1
machine.PC = 0x200

cpu.execute(0xE09E)

print("TEST 1: EX9E")
print("Expected PC: 0x202")
print("Actual PC:", hex(machine.PC))
print("Passed:", machine.PC == 0x202)


# Test EX9E: Do not skip if key is not pressed
machine.PC = 0x200
machine.keys[5] = 0

cpu.execute(0xE09E)

print("\nTEST 2: EX9E - key not pressed")
print("Expected PC: 0x200")
print("Actual PC:", hex(machine.PC))
print("Passed:", machine.PC == 0x200)


# Test EXA1: Skip if key is not pressed
machine.PC = 0x200
machine.keys[5] = 0

cpu.execute(0xE0A1)

print("\nTEST 3: EXA1")
print("Expected PC: 0x202")
print("Actual PC:", hex(machine.PC))
print("Passed:", machine.PC == 0x202)


# Test EXA1: Do not skip if key is pressed
machine.PC = 0x200
machine.keys[5] = 1

cpu.execute(0xE0A1)

print("\nTEST 4: EXA1 - key pressed")
print("Expected PC: 0x200")
print("Actual PC:", hex(machine.PC))
print("Passed:", machine.PC == 0x200)
