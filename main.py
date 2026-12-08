
import sys
import time
import ctypes

from chip8.machine import Machine
from chip8.cpu import CPU
from chip8.loader import load_font, load_rom
from chip8.display import print_screen


CLOCK_HZ = 1_000_000
TIMER_HZ = 60
MAX_INSTRUCTIONS = 100_000

# Physical keyboard key -> CHIP-8 keypad mapping
KEY_MAP = {
    ord("1"): 0x1,
    ord("2"): 0x2,
    ord("3"): 0x3,
    ord("4"): 0xC,

    ord("Q"): 0x4,
    ord("W"): 0x5,
    ord("E"): 0x6,
    ord("R"): 0xD,

    ord("A"): 0x7,
    ord("S"): 0x8,
    ord("D"): 0x9,
    ord("F"): 0xE,

    ord("Z"): 0xA,
    ord("X"): 0x0,
    ord("C"): 0xB,
    ord("V"): 0xF,
}


def read_keyboard():
    """Read the current physical keyboard state on Windows."""
    user32 = ctypes.windll.user32

    pressed_keys = set()

    for virtual_key in KEY_MAP:
        if user32.GetAsyncKeyState(virtual_key) & 0x8000:
            pressed_keys.add(virtual_key)

    escape_pressed = bool(user32.GetAsyncKeyState(0x1B) & 0x8000)

    return pressed_keys, escape_pressed


def update_chip8_keys(cpu, previous_keys, current_keys):
    """Update CHIP-8 keypad state when physical keys change."""

    for physical_key, chip8_key in KEY_MAP.items():
        was_pressed = physical_key in previous_keys
        is_pressed = physical_key in current_keys

        if was_pressed != is_pressed:
            cpu.set_key(chip8_key, is_pressed)


def main():
    if len(sys.argv) != 2:
        print("Usage: python main.py <path_to_rom>")
        return

    rom_path = sys.argv[1]

    machine = Machine()
    load_font(machine.memory)
    load_rom(machine.memory, rom_path)

    cpu = CPU(machine)

    print("\nCHIP-8 emulator started.")
    print(f"Clock: {CLOCK_HZ:,} Hz")
    print(f"Instruction limit: {MAX_INSTRUCTIONS:,}")
    print("\nKeyboard mapping:")
    print("1 2 3 4")
    print("Q W E R")
    print("A S D F")
    print("Z X C V")
    print("\nPress ESC to stop the emulator.")

    start_time = time.perf_counter()
    next_timer_tick = start_time + (1 / TIMER_HZ)

    executed = 0
    previous_keys = set()

    try:
        while executed < MAX_INSTRUCTIONS:

            # Read physical keyboard
            current_keys, escape_pressed = read_keyboard()

            if escape_pressed:
                print("\nESC pressed. Emulator stopped.")
                break

            # Update CHIP-8 keypad
            update_chip8_keys(cpu, previous_keys, current_keys)
            previous_keys = current_keys

            # Execute one instruction
            result = cpu.step()

            if result:
                executed += 1

            elif not cpu.waiting_for_key:
                print("\nCPU stopped.")
                break

            # Update timers at 60 Hz
            now = time.perf_counter()

            while now >= next_timer_tick:
                cpu.tick_timers()
                next_timer_tick += 1 / TIMER_HZ

            # Pace execution according to the emulated clock
            target_time = start_time + (cpu.cycles / CLOCK_HZ)
            remaining = target_time - time.perf_counter()

            if cpu.waiting_for_key:
                time.sleep(0.001)
            elif remaining > 0:
                time.sleep(remaining)

        else:
            print("\nInstruction limit reached.")

    except KeyboardInterrupt:
        print("\nEmulator interrupted.")

    finally:
        # Release all keys when the emulator exits
        for chip8_key in KEY_MAP.values():
            cpu.set_key(chip8_key, False)

        print("\nFinal display:")
        print_screen(machine.display)

        total = cpu.cache_hits + cpu.cache_misses

        print("\nPerformance summary")
        print("-------------------")
        print(f"Instructions executed: {executed}")
        print(f"Total cycles: {cpu.cycles}")
        print(f"Cache hits: {cpu.cache_hits}")
        print(f"Cache misses: {cpu.cache_misses}")

        if total:
            print(f"Cache hit rate: {cpu.cache_hits / total * 100:.2f}%")

        print(f"Delay timer: {machine.delay_timer}")
        print(f"Sound timer: {machine.sound_timer}")


if __name__ == "__main__":
    main()

