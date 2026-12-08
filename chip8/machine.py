# The state of the CHIP-8 computer: everything the CPU can read or change.

MEMORY_SIZE = 4096
FONT_START = 0x050
PROGRAM_START = 0x200
SCREEN_WIDTH = 64
SCREEN_HEIGHT = 32


class Machine:
    def __init__(self):
        self.reset()

    def reset(self):
        # 4 KB of memory, every byte starts at 0
        self.memory = bytearray(MEMORY_SIZE)

        # 16 general registers V0..VF, 8 bits each (VF is also the flag register)
        self.V = [0] * 16

        # 16-bit index register, used for memory addresses
        self.I = 0

        # Program counter: games start at 0x200
        self.PC = PROGRAM_START

        # Return addresses for subroutine calls (max 16)
        self.stack = []

        # Both timers count down 60 times per second
        self.delay_timer = 0
        self.sound_timer = 0

        # Screen: 32 rows of 64 pixels, 0 = off, 1 = on
        self.display = [[0] * SCREEN_WIDTH for _ in range(SCREEN_HEIGHT)]

        # Keypad: 16 keys (0 to F), True while pressed
        self.keys = [False] * 16