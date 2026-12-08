<<<<<<< HEAD

import random
from collections import OrderedDict

from .trace import trace_instruction


class CPU:
    def __init__(self, machine):
        self.machine = machine

        self.waiting_for_key = False
        self.waiting_register = None

        # Performance counters
        self.cycles = 0
        self.cache_hits = 0
        self.cache_misses = 0

        # Instruction cache with LRU replacement
        self.cache_capacity = 64
        self.instruction_cache = OrderedDict()

        self.trace_enabled = True

    def fetch(self):
        m = self.machine
        pc = m.PC

        if pc < 0 or pc + 1 >= len(m.memory):
            raise ValueError(
                f"Program counter out of memory bounds: {pc}"
            )

        opcode = (m.memory[pc] << 8) | m.memory[pc + 1]
        m.PC += 2

        return opcode

    def decode(self, opcode):
        return {
            "X": (opcode >> 8) & 0xF,
            "Y": (opcode >> 4) & 0xF,
            "N": opcode & 0xF,
            "NN": opcode & 0xFF,
            "NNN": opcode & 0xFFF
        }

    def step(self):
        """Fetch and execute one instruction, updating cycle counts."""

        if self.waiting_for_key:
            return False

        m = self.machine
        instruction_pc = m.PC

        opcode = self.fetch()

        # Instruction cache lookup
        if instruction_pc in self.instruction_cache:
            self.cache_hits += 1
            self.instruction_cache.move_to_end(instruction_pc)
            cache_miss = False
        else:
            self.cache_misses += 1
            cache_miss = True

            self.instruction_cache[instruction_pc] = opcode

            if len(self.instruction_cache) > self.cache_capacity:
                self.instruction_cache.popitem(last=False)

        # Instruction tracing
        if self.trace_enabled:
            trace_instruction(
                instruction_pc,
                opcode,
                m.V,
                m.I
            )

        self.execute(opcode)

        # Base instruction cost
        instruction_cycles = 1

        # Cache miss penalty
        if cache_miss:
            instruction_cycles += 35

        # DXYN costs 1 + 2N cycles
        if opcode & 0xF000 == 0xD000:
            instruction_cycles += 2 * (opcode & 0x000F)

        self.cycles += instruction_cycles

        return True

    def run(self, max_steps=None):
        """Execute instructions until max_steps or key wait."""

        executed = 0

        while max_steps is None or executed < max_steps:
            if not self.step():
                break

            executed += 1

        return executed

    def tick_timers(self):
        """Decrease delay and sound timers by one tick."""

        if self.machine.delay_timer > 0:
            self.machine.delay_timer -= 1

        if self.machine.sound_timer > 0:
            self.machine.sound_timer -= 1

    def execute(self, opcode):
        m = self.machine
        decoded = self.decode(opcode)

        x = decoded["X"]
        y = decoded["Y"]
        n = decoded["N"]
        nn = decoded["NN"]
        nnn = decoded["NNN"]

        # 00EE: Return from subroutine
        if opcode == 0x00EE:
            if not m.stack:
                raise ValueError("Stack underflow")

            m.PC = m.stack.pop()
            m.SP = len(m.stack)

        # 00E0: Clear display
        elif opcode == 0x00E0:
            m.display = [
                [0 for _ in range(64)]
                for _ in range(32)
            ]

        # 1NNN: Jump
        elif opcode & 0xF000 == 0x1000:
            m.PC = nnn

        # 2NNN: Call subroutine
        elif opcode & 0xF000 == 0x2000:
            if len(m.stack) >= 16:
                raise ValueError("Stack overflow")

            m.stack.append(m.PC)
            m.SP = len(m.stack)
            m.PC = nnn

        # 3XNN: Skip if VX == NN
        elif opcode & 0xF000 == 0x3000:
            if m.V[x] == nn:
                m.PC += 2

        # 4XNN: Skip if VX != NN
        elif opcode & 0xF000 == 0x4000:
            if m.V[x] != nn:
                m.PC += 2

        # 5XY0: Skip if VX == VY
        elif opcode & 0xF00F == 0x5000:
            if m.V[x] == m.V[y]:
                m.PC += 2

        # 6XNN: Set VX = NN
        elif opcode & 0xF000 == 0x6000:
            m.V[x] = nn

        # 7XNN: Add NN to VX
        elif opcode & 0xF000 == 0x7000:
            m.V[x] = (m.V[x] + nn) & 0xFF

        # 8XY0 through 8XYF: Arithmetic and logic
        elif opcode & 0xF000 == 0x8000:

            # 8XY0: VX = VY
            if n == 0x0:
                m.V[x] = m.V[y]

            # 8XY1: VX = VX OR VY
            elif n == 0x1:
                m.V[x] |= m.V[y]

            # 8XY2: VX = VX AND VY
            elif n == 0x2:
                m.V[x] &= m.V[y]

            # 8XY3: VX = VX XOR VY
            elif n == 0x3:
                m.V[x] ^= m.V[y]

            # 8XY4: VX = VX + VY, VF = carry
            elif n == 0x4:
                result = m.V[x] + m.V[y]
                m.V[0xF] = 1 if result > 0xFF else 0
                m.V[x] = result & 0xFF

            # 8XY5: VX = VX - VY, VF = NOT borrow
            elif n == 0x5:
                vx = m.V[x]
                vy = m.V[y]

                m.V[0xF] = 1 if vx >= vy else 0
                m.V[x] = (vx - vy) & 0xFF

            # 8XY6: Shift VX right, VF = least significant bit
            elif n == 0x6:
                value = m.V[x]
                m.V[0xF] = value & 0x1
                m.V[x] = value >> 1

            # 8XY7: VX = VY - VX, VF = NOT borrow
            elif n == 0x7:
                vx = m.V[x]
                vy = m.V[y]

                m.V[0xF] = 1 if vy >= vx else 0
                m.V[x] = (vy - vx) & 0xFF

            # 8XYE: Shift VX left, VF = most significant bit
            elif n == 0xE:
                value = m.V[x]
                m.V[0xF] = (value >> 7) & 0x1
                m.V[x] = (value << 1) & 0xFF

            # 8XYF: Team G custom division
            # VX = VX / VY
            # VF = remainder
            # If VY = 0, VX and VF both become 0xFF
            elif n == 0xF:
                vx = m.V[x]
                vy = m.V[y]

                if vy == 0:
                    m.V[x] = 0xFF
                    m.V[0xF] = 0xFF
                else:
                    quotient = vx // vy
                    remainder = vx % vy

                    m.V[x] = quotient
                    m.V[0xF] = remainder

            else:
                raise ValueError(
                    f"Unsupported 8XY instruction: 0x{opcode:04X}"
                )

        # 9XY0: Skip if VX != VY
        elif opcode & 0xF00F == 0x9000:
            if m.V[x] != m.V[y]:
                m.PC += 2

        # ANNN: Set I = NNN
        elif opcode & 0xF000 == 0xA000:
            m.I = nnn

        # CXNN: Random number AND NN
        elif opcode & 0xF000 == 0xC000:
            m.V[x] = random.randint(0, 255) & nn

        # DXYN: Draw sprite
        elif opcode & 0xF000 == 0xD000:
            self.draw_sprite(x, y, n)

        # EX9E: Skip if key VX is pressed
        elif opcode & 0xF0FF == 0xE09E:
            key = m.V[x]

            if 0 <= key < 16 and m.keys[key]:
                m.PC += 2

        # EXA1: Skip if key VX is not pressed
        elif opcode & 0xF0FF == 0xE0A1:
            key = m.V[x]

            if not (0 <= key < 16 and m.keys[key]):
                m.PC += 2

        # FX07: Read delay timer
        elif opcode & 0xF0FF == 0xF007:
            m.V[x] = m.delay_timer

        # FX0A: Wait for key press
        elif opcode & 0xF0FF == 0xF00A:
            self.waiting_for_key = True
            self.waiting_register = x

            # Check whether a key is already pressed
            for key in range(16):
                if m.keys[key]:
                    m.V[x] = key
                    self.waiting_for_key = False
                    self.waiting_register = None
                    break

        # FX15: Set delay timer
        elif opcode & 0xF0FF == 0xF015:
            m.delay_timer = m.V[x]

        # FX18: Set sound timer
        elif opcode & 0xF0FF == 0xF018:
            m.sound_timer = m.V[x]

        # FX1E: Add VX to I
        elif opcode & 0xF0FF == 0xF01E:
            m.I += m.V[x]

        # FX29: Font character address
        elif opcode & 0xF0FF == 0xF029:
            digit = m.V[x] & 0x0F
            m.I = 0x050 + (digit * 5)

        # FX33: Store BCD representation
        elif opcode & 0xF0FF == 0xF033:
            value = m.V[x]

            if m.I < 0 or m.I + 2 >= len(m.memory):
                raise ValueError("BCD memory address out of bounds")

            m.memory[m.I] = value // 100
            m.memory[m.I + 1] = (value // 10) % 10
            m.memory[m.I + 2] = value % 10

        # FX55: Store V0 through VX in memory
        elif opcode & 0xF0FF == 0xF055:
            if m.I < 0 or m.I + x >= len(m.memory):
                raise ValueError("Register storage address out of bounds")

            for i in range(x + 1):
                m.memory[m.I + i] = m.V[i]

        # FX65: Load V0 through VX from memory
        elif opcode & 0xF0FF == 0xF065:
            if m.I < 0 or m.I + x >= len(m.memory):
                raise ValueError("Register loading address out of bounds")

            for i in range(x + 1):
                m.V[i] = m.memory[m.I + i]

        else:
            raise ValueError(
                f"Unsupported opcode: 0x{opcode:04X}"
            )

    def set_key(self, key, pressed):
        """Set a CHIP-8 key state and handle FX0A."""

        if not 0 <= key < 16:
            raise ValueError("Key must be between 0 and 15")

        self.machine.keys[key] = 1 if pressed else 0

        if pressed and self.waiting_for_key:
            self.machine.V[self.waiting_register] = key
            self.waiting_for_key = False
            self.waiting_register = None

    def draw_sprite(self, x, y, height):
        """Draw an 8-pixel-wide sprite and detect collisions."""

        m = self.machine
        m.V[0xF] = 0

        for row in range(height):
            address = m.I + row

            if address >= len(m.memory):
                raise ValueError(
                    "Sprite data address out of memory bounds"
                )

            sprite = m.memory[address]

            for bit in range(8):
                if sprite & (0x80 >> bit):
                    screen_x = m.V[x] + bit
                    screen_y = m.V[y] + row

                    # Keep drawing within screen boundaries
                    if screen_x < 64 and screen_y < 32:
                        if m.display[screen_y][screen_x] == 1:
                            m.V[0xF] = 1

                        m.display[screen_y][screen_x] ^= 1
=======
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
>>>>>>> c1f231484c92a5e05a2e0b216fe05bb9cae1340c
