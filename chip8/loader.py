
# CHIP-8 Loader


# Memory addresses
FONT_START = 0x050
PROGRAM_START = 0x200
MEMORY_SIZE = 4096


# Built-in CHIP-8 font
# Each character (0-F) occupies 5 bytes
FONTSET = [
    0xF0, 0x90, 0x90, 0x90, 0xF0,  # 0
    0x20, 0x60, 0x20, 0x20, 0x70,  # 1
    0xF0, 0x10, 0xF0, 0x80, 0xF0,  # 2
    0xF0, 0x10, 0xF0, 0x10, 0xF0,  # 3
    0x90, 0x90, 0xF0, 0x10, 0x10,  # 4
    0xF0, 0x80, 0xF0, 0x10, 0xF0,  # 5
    0xF0, 0x80, 0xF0, 0x90, 0xF0,  # 6
    0xF0, 0x10, 0x20, 0x40, 0x40,  # 7
    0xF0, 0x90, 0xF0, 0x90, 0xF0,  # 8
    0xF0, 0x90, 0xF0, 0x10, 0xF0,  # 9
    0xF0, 0x90, 0xF0, 0x90, 0x90,  # A
    0xE0, 0x90, 0xE0, 0x90, 0xE0,  # B
    0xF0, 0x80, 0x80, 0x80, 0xF0,  # C
    0xE0, 0x90, 0x90, 0x90, 0xE0,  # D
    0xF0, 0x80, 0xF0, 0x80, 0xF0,  # E
    0xF0, 0x80, 0xF0, 0x80, 0x80   # F
]


def load_font(memory):
    """Load the CHIP-8 font into memory at address 0x050."""

    if len(memory) < MEMORY_SIZE:
        raise ValueError("Memory must have at least 4096 bytes.")

    for i, byte in enumerate(FONTSET):
        memory[FONT_START + i] = byte

    print("Font loaded successfully!")


def load_rom(memory, rom_path):
    """Load a CHIP-8 game ROM into memory at address 0x200."""

    with open(rom_path, "rb") as rom_file:
        rom_data = rom_file.read()

    if not rom_data:
        raise ValueError("ROM file is empty.")

    if PROGRAM_START + len(rom_data) > len(memory):
        raise ValueError("ROM is too large for CHIP-8 memory.")

    for i, byte in enumerate(rom_data):
        memory[PROGRAM_START + i] = byte

    print("ROM loaded successfully!")
    print(f"ROM size: {len(rom_data)} bytes")
    print(f"Loaded at address: {hex(PROGRAM_START)}")
