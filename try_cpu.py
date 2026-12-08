# Temporary test for Person A: runs a ROM for a while and prints the screen as text.



import sys
from chip8.machine import Machine, PROGRAM_START
from chip8.cpu import step

m = Machine()
with open(sys.argv[1], "rb") as f:
    rom = f.read()
m.memory[PROGRAM_START:PROGRAM_START + len(rom)] = rom

for _ in range(1000):
    step(m)

for row in m.display:
    print("".join("#" if pixel else " " for pixel in row)) 
