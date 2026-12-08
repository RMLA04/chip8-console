from chip8.machine import Machine
from chip8.cpu import CPU

machine = Machine()
cpu = CPU(machine)

# Jump to its own address: first execution misses,
# second execution hits.
machine.memory[0x200] = 0x12
machine.memory[0x201] = 0x00

cpu.step()
assert cpu.cycles == 36
assert cpu.cache_misses == 1

cpu.step()
assert cpu.cycles == 37
assert cpu.cache_hits == 1

print("Cache miss test: PASSED (36 cycles)")
print("Cache hit test: PASSED (1 cycle)")