

from chip8.machine import Machine
from chip8.cpu import CPU

# Create machine and CPU
machine = Machine()
cpu = CPU(machine)

# =================================
# TEST 1: FETCH
# =================================

machine.memory[0x200] = 0x60
machine.memory[0x201] = 0x0A

opcode = cpu.fetch()

print("\nTEST 1: FETCH")
print("Opcode:", hex(opcode))
print("PC:", hex(machine.PC))

# =================================
# TEST 2: DECODE
# =================================

decoded = cpu.decode(opcode)

print("\nTEST 2: DECODE")
print(decoded)

# =================================
# TEST 3: 6XNN
# =================================

cpu.execute(0x600A)

print("\nTEST 3: 6XNN")
print("V0:", machine.V[0])

# =================================
# TEST 4: 7XNN
# =================================

cpu.execute(0x7005)

print("\nTEST 4: 7XNN")
print("V0:", machine.V[0])

# =================================
# TEST 5: ANNN
# =================================

cpu.execute(0xA300)

print("\nTEST 5: ANNN")
print("I:", hex(machine.I))

# =================================
# TEST 6: 1NNN
# =================================

cpu.execute(0x1200)

print("\nTEST 6: 1NNN")
print("PC:", hex(machine.PC))

# =================================
# TEST 7: 00E0
# =================================

machine.display[5][5] = 1
cpu.execute(0x00E0)

print("\nTEST 7: 00E0")
print("Pixel after clearing:", machine.display[5][5])

# =================================
# TEST 8: DXYN
# =================================

machine.I = 0x300
machine.memory[0x300] = 0xF0

machine.V[0] = 10
machine.V[1] = 5

cpu.execute(0xD011)

print("\nTEST 8: DXYN")
print("First sprite pixel:", machine.display[5][10])
print("Collision flag:", machine.V[0xF])

print("\nAll CPU tests completed!")
