# The CPU: fetch, decode and execute one instruction at a time.

from chip8.machine import SCREEN_WIDTH, SCREEN_HEIGHT


def step(m):
    """Run exactly one instruction on machine m. Returns the opcode."""

    # Fetch: two bytes, high byte first, then move PC to the next instruction
    opcode = (m.memory[m.PC] << 8) | m.memory[m.PC + 1]
    m.PC = (m.PC + 2) & 0xFFF

    # Decode: pull out the parts of the opcode with masks and shifts
    first = (opcode & 0xF000) >> 12
    X = (opcode & 0x0F00) >> 8
    Y = (opcode & 0x00F0) >> 4
    N = opcode & 0x000F
    NN = opcode & 0x00FF
    NNN = opcode & 0x0FFF

    # Execute
    if first == 0x0:
        if opcode == 0x00E0:
            clear_screen(m)

    elif first == 0x1:
        m.PC = NNN

    elif first == 0x6:
        m.V[X] = NN

    elif first == 0x7:
        m.V[X] = (m.V[X] + NN) & 0xFF

    elif first == 0xA:
        m.I = NNN

    elif first == 0xD:
        draw_sprite(m, X, Y, N)

    else:
        raise NotImplementedError(f"Opcode {opcode:04X} at {m.PC - 2:03X} not done yet")

    return opcode


def clear_screen(m):
    # 00E0: turn every pixel off
    for y in range(SCREEN_HEIGHT):
        for x in range(SCREEN_WIDTH):
            m.display[y][x] = 0


def draw_sprite(m, X, Y, N):
    # DXYN: draw N rows from memory at I, starting at (VX, VY)
    x_start = m.V[X] % SCREEN_WIDTH      # starting position wraps
    y_start = m.V[Y] % SCREEN_HEIGHT
    m.V[0xF] = 0                         # reset collision flag

    for row in range(N):
        y = y_start + row
        if y >= SCREEN_HEIGHT:           # past the bottom: clip, stop drawing
            return

        sprite_byte = m.memory[(m.I + row) & 0xFFF]

        for col in range(8):
            x = x_start + col
            if x >= SCREEN_WIDTH:        # past the right edge: clip this row
                break

            sprite_pixel = (sprite_byte >> (7 - col)) & 1
            if sprite_pixel == 1:
                if m.display[y][x] == 1:
                    m.V[0xF] = 1         # collision: a pixel is turned off
                m.display[y][x] ^= 1
