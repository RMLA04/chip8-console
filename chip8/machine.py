
# CHIP-8 Machine State
# Shared implementation: Person A + Person B

class Machine:

    def __init__(self):
        # 4 KB memory (4096 bytes)
        self.memory = [0] * 4096

        # 16 general-purpose 8-bit registers (V0-VF)
        self.V = [0] * 16

        # Index register
        self.I = 0

        # Program counter starts at 0x200
        self.PC = 0x200

        # Stack for subroutine return addresses
        self.stack = []

        # Stack pointer
        self.SP = 0

        # Delay and sound timers
        self.delay_timer = 0
        self.sound_timer = 0

        # Screen: 64 columns x 32 rows
        self.display = [
            [0 for _ in range(64)]
            for _ in range(32)
        ]

        # 16 keyboard keys (0-F)
        self.keys = [0] * 16

    def reset(self):
        """Reset the machine to its initial state."""
        self.__init__()
