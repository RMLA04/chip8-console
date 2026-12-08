
from chip8.trace import trace_instruction

# Create 16 registers
V = [0] * 16

# Set some test values
V[0] = 10
V[1] = 20
V[2] = 30
V[15] = 255

# Set index register
I = 0x300

# Print CPU trace
trace_instruction(
    pc=0x200,
    opcode=0x600A,
    registers=V,
    index=I
)
