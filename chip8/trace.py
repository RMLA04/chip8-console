
# CHIP-8 Trace Mode


REGISTER_COUNT = 16


def trace_instruction(pc, opcode, registers, index):
    """
    Print CPU state for debugging.

    pc        : Program counter
    opcode    : Current instruction
    registers : List of 16 registers (V0-VF)
    index     : Index register I
    """

    print(f"PC: 0x{pc:03X} | Opcode: 0x{opcode:04X}")

    # Print all 16 registers
    for i in range(REGISTER_COUNT):
        print(f"V{i:X}: {registers[i]:02X}", end=" ")

        # Four registers per line
        if (i + 1) % 4 == 0:
            print()

    print(f"I: 0x{index:03X}")
    print("-" * 40)
