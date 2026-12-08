
from chip8.machine import Machine

# Create a CHIP-8 machine
chip8 = Machine()

# Check machine components
print("Memory size:", len(chip8.memory))
print("Register count:", len(chip8.V))
print("Program counter:", hex(chip8.PC))
print("Index register:", chip8.I)
print("Stack:", chip8.stack)
print("Stack pointer:", chip8.SP)
print("Delay timer:", chip8.delay_timer)
print("Sound timer:", chip8.sound_timer)
print("Display height:", len(chip8.display))
print("Display width:", len(chip8.display[0]))
print("Keyboard keys:", len(chip8.keys))
