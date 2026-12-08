
from chip8.machine import Machine
from chip8.cpu import CPU


def check(name, condition):
    print(f"{name}: {'PASSED' if condition else 'FAILED'}")


machine = Machine()
cpu = CPU(machine)

# FX07: Read delay timer
machine.delay_timer = 100
cpu.execute(0xF007)
check("FX07 - Read delay timer", machine.V[0] == 100)


# FX0A: Wait for key press
machine.V[1] = 0
cpu.execute(0xF10A)

check(
    "FX0A - Waiting for key",
    cpu.waiting_for_key and cpu.waiting_register == 1
)

cpu.set_key(5, True)
check("FX0A - Still waiting while key is held", cpu.waiting_for_key)
cpu.set_key(5, False)

check("FX0A - Capture pressed key", machine.V[1] == 5)
check("FX0A - Stop waiting", not cpu.waiting_for_key)


# FX15: Set delay timer
machine.V[2] = 60
cpu.execute(0xF215)
check("FX15 - Set delay timer", machine.delay_timer == 60)


# FX18: Set sound timer
machine.V[3] = 40
cpu.execute(0xF318)
check("FX18 - Set sound timer", machine.sound_timer == 40)


# FX1E: Add VX to I
machine.I = 0x300
machine.V[4] = 5
cpu.execute(0xF41E)
check("FX1E - Add register to I", machine.I == 0x305)


# FX29: Font character address
machine.V[5] = 0xA
cpu.execute(0xF529)
check("FX29 - Font address", machine.I == 0x050 + (10 * 5))


# FX33: BCD conversion
machine.I = 0x350
machine.V[6] = 234
cpu.execute(0xF633)

check(
    "FX33 - BCD conversion",
    machine.memory[0x350:0x353] == [2, 3, 4]
)


# FX55: Store registers in memory
machine.I = 0x400
machine.V[0] = 10
machine.V[1] = 20
machine.V[2] = 30

cpu.execute(0xF255)

check(
    "FX55 - Store registers",
    machine.memory[0x400:0x403] == [10, 20, 30]
)
check("FX55 - I moves past stored registers", machine.I == 0x403)


# FX65: Load registers from memory
machine.V[0] = 0
machine.V[1] = 0
machine.V[2] = 0

machine.I = 0x400      # FX55 moved I forward, so point it back at the data
cpu.execute(0xF265)

check(
    "FX65 - Load registers",
    machine.V[0:3] == [10, 20, 30]
)


print("\nAll FX instruction tests completed!")
