
from chip8.machine import Machine
from chip8.cpu import CPU

machine = Machine()
cpu = CPU(machine)

# Test 6XNN: V0 = 10
cpu.execute(0x600A)

print("V0:", machine.V[0])
print("Expected: 10")

# Test 7XNN: V0 = V0 + 5
cpu.execute(0x7005)

print("V0 after addition:", machine.V[0])
print("Expected: 15")

# Test ANNN: I = 0x300
cpu.execute(0xA300)

print("I:", hex(machine.I))
print("Expected: 0x300")
