
from chip8.display import print_screen

# Create an empty 64 x 32 screen
display = [
    [0 for x in range(64)]
    for y in range(32)
]

# Draw a small test pattern
display[2][2] = 1
display[2][3] = 1
display[2][4] = 1

display[3][2] = 1
display[3][4] = 1

display[4][2] = 1
display[4][3] = 1
display[4][4] = 1

# Print the screen
print_screen(display)
