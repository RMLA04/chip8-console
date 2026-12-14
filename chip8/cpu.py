
import random

from .trace import trace_instruction

# Cycle costs from the brief (week 3) and the Team G variant sheet
DXYN_COST_PER_ROW = 2


def instruction_cycles(opcode):
    """Cycles one instruction costs on our multi-cycle CPU (no pipeline, no cache).

    arithmetic/logic 1, jumps and skips 2, call and return 3,
    FX55/FX65/FX33 1 + 1 per byte, DXYN 1 + 2 per row (Team G).
    """
    first = opcode >> 12
    x = (opcode >> 8) & 0xF
    low = opcode & 0xFF

    if opcode == 0x00EE or first == 0x2:              # return, call
        return 3
    if first in (0x1, 0xB, 0x3, 0x4, 0x5, 0x9, 0xE):  # jumps and skips
        return 2
    if first == 0xD:                                   # draw: 1 + 2 per row
        return 1 + DXYN_COST_PER_ROW * (opcode & 0xF)
    if first == 0xF and low == 0x33:                   # BCD writes 3 bytes
        return 1 + 3
    if first == 0xF and low in (0x55, 0x65):           # X + 1 bytes
        return 1 + (x + 1)
    return 1                                           # everything else


class CPU:
    def __init__(self, machine):
        self.machine = machine

        self.waiting_for_key = False
        self.waiting_register = None
        self.pressed_key = None      # FX0A: key pressed, waiting for its release
        self.drew_sprite = False     # set by DXYN, cleared by the main loop each frame

        # Total cycles, using the brief's cost for each instruction.
        # (The cache is simulated separately, in analysis/cache_sim.py.)
        self.cycles = 0

        # Off by default: printing every instruction makes games far too slow
        self.trace_enabled = False

        # Week 3: memory access log (one CSV line per instruction)
        self.log_file = None
        self.reads = []
        self.writes = []

    def start_log(self, path):
        """Log every instruction's PC, opcode and memory addresses to a CSV file."""
        self.log_file = open(path, "w")
        self.log_file.write("pc,opcode,reads,writes\n")

    def stop_log(self):
        if self.log_file:
            self.log_file.close()
            self.log_file = None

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

        # The fetch itself reads two bytes of memory
        self.reads = [instruction_pc, instruction_pc + 1]
        self.writes = []

        opcode = self.fetch()

        # Instruction tracing
        if self.trace_enabled:
            trace_instruction(
                instruction_pc,
                opcode,
                m.V,
                m.I
            )

        self.execute(opcode)

        if self.log_file:
            self.log_file.write(
                f"{instruction_pc:03X},{opcode:04X},"
                f"{';'.join(f'{a:03X}' for a in self.reads)},"
                f"{';'.join(f'{a:03X}' for a in self.writes)}\n"
            )

        self.cycles += instruction_cycles(opcode)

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

        # 0NNN: Ignore (machine code routine on the original hardware)
        elif opcode & 0xF000 == 0x0000:
            pass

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
                m.V[0xF] = 0

            # 8XY2: VX = VX AND VY
            elif n == 0x2:
                m.V[x] &= m.V[y]
                m.V[0xF] = 0

            # 8XY3: VX = VX XOR VY
            elif n == 0x3:
                m.V[x] ^= m.V[y]
                m.V[0xF] = 0

            # 8XY4: VX = VX + VY, VF = carry
            elif n == 0x4:
                result = m.V[x] + m.V[y]
                flag = 1 if result > 0xFF else 0
                m.V[x] = result & 0xFF
                m.V[0xF] = flag          # flag written last, so 8FY4 ends with the flag

            # 8XY5: VX = VX - VY, VF = NOT borrow
            elif n == 0x5:
                vx = m.V[x]
                vy = m.V[y]

                flag = 1 if vx >= vy else 0
                m.V[x] = (vx - vy) & 0xFF
                m.V[0xF] = flag

            # 8XY6: VX = VY shifted right, VF = bit shifted out
            elif n == 0x6:
                value = m.V[y]
                flag = value & 0x1
                m.V[x] = value >> 1
                m.V[0xF] = flag

            # 8XY7: VX = VY - VX, VF = NOT borrow
            elif n == 0x7:
                vx = m.V[x]
                vy = m.V[y]

                flag = 1 if vy >= vx else 0
                m.V[x] = (vy - vx) & 0xFF
                m.V[0xF] = flag

            # 8XYE: VX = VY shifted left, VF = bit shifted out
            elif n == 0xE:
                value = m.V[y]
                flag = (value >> 7) & 0x1
                m.V[x] = (value << 1) & 0xFF
                m.V[0xF] = flag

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

        # BNNN: Jump to NNN + V0
        elif opcode & 0xF000 == 0xB000:
            m.PC = nnn + m.V[0]

        # CXNN: Random number AND NN
        elif opcode & 0xF000 == 0xC000:
            m.V[x] = random.randint(0, 255) & nn

        # DXYN: Draw sprite
        elif opcode & 0xF000 == 0xD000:
            self.draw_sprite(x, y, n)
            # Display wait: the main loop ends the frame after a draw
            self.drew_sprite = True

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

        # FX0A: Wait for a key press AND release, store the key in VX
        # The CPU pauses (step() returns False) until set_key() sees the
        # release, like the original COSMAC VIP.
        elif opcode & 0xF0FF == 0xF00A:
            self.waiting_for_key = True
            self.waiting_register = x
            self.pressed_key = None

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

            self.writes += [m.I, m.I + 1, m.I + 2]
            m.memory[m.I] = value // 100
            m.memory[m.I + 1] = (value // 10) % 10
            m.memory[m.I + 2] = value % 10

        # FX55: Store V0 through VX in memory
        elif opcode & 0xF0FF == 0xF055:
            if m.I < 0 or m.I + x >= len(m.memory):
                raise ValueError("Register storage address out of bounds")

            for i in range(x + 1):
                m.memory[m.I + i] = m.V[i]
                self.writes.append(m.I + i)

            # Original CHIP-8: I moves past the registers it stored
            m.I = (m.I + x + 1) & 0xFFF

        # FX65: Load V0 through VX from memory
        elif opcode & 0xF0FF == 0xF065:
            if m.I < 0 or m.I + x >= len(m.memory):
                raise ValueError("Register loading address out of bounds")

            for i in range(x + 1):
                m.V[i] = m.memory[m.I + i]
                self.reads.append(m.I + i)

            # Original CHIP-8: I moves past the registers it loaded
            m.I = (m.I + x + 1) & 0xFFF

        else:
            raise ValueError(
                f"Unsupported opcode: 0x{opcode:04X}"
            )

    def set_key(self, key, pressed):
        """Set a CHIP-8 key state and handle FX0A."""

        if not 0 <= key < 16:
            raise ValueError("Key must be between 0 and 15")

        self.machine.keys[key] = 1 if pressed else 0

        if not self.waiting_for_key:
            return

        if pressed and self.pressed_key is None:
            # Remember the key, but keep waiting for its release
            self.pressed_key = key

        elif not pressed and key == self.pressed_key:
            # Released: now store it and let the CPU continue
            self.machine.V[self.waiting_register] = key
            self.waiting_for_key = False
            self.waiting_register = None
            self.pressed_key = None

    def draw_sprite(self, x, y, height):
        """Draw an 8-pixel-wide sprite and detect collisions."""

        m = self.machine

        # Read the start position BEFORE resetting VF (matters for DF..)
        # The start wraps around the screen; pixels past the edge are clipped
        start_x = m.V[x] % 64
        start_y = m.V[y] % 32

        m.V[0xF] = 0

        for row in range(height):
            address = m.I + row

            if address >= len(m.memory):
                raise ValueError(
                    "Sprite data address out of memory bounds"
                )

            sprite = m.memory[address]
            self.reads.append(address)

            for bit in range(8):
                if sprite & (0x80 >> bit):
                    screen_x = start_x + bit
                    screen_y = start_y + row

                    # Keep drawing within screen boundaries
                    if screen_x < 64 and screen_y < 32:
                        if m.display[screen_y][screen_x] == 1:
                            m.V[0xF] = 1

                        m.display[screen_y][screen_x] ^= 1
