from chip8.machine import Machine
from chip8.cpu import CPU

machine = Machine()
cpu = CPU(machine)

# CXNN: V0 = random number AND 0x0F
cpu.execute(0xC00F)

print("Random result:", machine.V[0])
print("Test passed:", 0 <= machine.V[0] <= 15)