"""CHIP-8 console: runs a ROM in a pygame window.

Usage:
    python main.py roms/games/pong.ch8
    python main.py roms/tests/5-quirks.ch8 --ipf 15
    python main.py roms/games/pong.ch8 --log traces/pong.csv
    python main.py roms/games/snake.ch8 --log analysis/snake.csv --seconds 120
    python main.py roms/tests/2-ibm-logo.ch8 --trace

Controls:
    CHIP-8 keypad      1 2 3 4 / Q W E R / A S D F / Z X C V
    P                  pause / resume
    N                  step one instruction (while paused)
    Backspace          reset (reload the ROM)
    + / -              more / fewer instructions per frame
    Esc                quit
"""

import argparse

import pygame

from chip8.machine import Machine
from chip8.cpu import CPU
from chip8.loader import load_font, load_rom

# Person B's drawing and sound. Until they exist, simple fallbacks are used.
try:
    from chip8.display import draw_screen
except ImportError:
    draw_screen = None

try:
    from chip8.sound import start_beep, stop_beep
except ImportError:
    def start_beep():
        pass

    def stop_beep():
        pass


FPS = 60                 # frames per second; timers also tick at 60 Hz
DEFAULT_IPF = 11         # instructions per frame (about 660 per second)
SCALE = 10               # each CHIP-8 pixel is a 10x10 square
FOREGROUND = (160, 32, 240)   # purple (Team G variant sheet)
BACKGROUND = (0, 0, 0)        # black

# Physical key -> CHIP-8 key. The layout keeps the original 4x4 keypad shape:
#   1 2 3 C        1 2 3 4
#   4 5 6 D   <-   Q W E R
#   7 8 9 E        A S D F
#   A 0 B F        Z X C V
KEY_MAP = {
    pygame.K_1: 0x1, pygame.K_2: 0x2, pygame.K_3: 0x3, pygame.K_4: 0xC,
    pygame.K_q: 0x4, pygame.K_w: 0x5, pygame.K_e: 0x6, pygame.K_r: 0xD,
    pygame.K_a: 0x7, pygame.K_s: 0x8, pygame.K_d: 0x9, pygame.K_f: 0xE,
    pygame.K_z: 0xA, pygame.K_x: 0x0, pygame.K_c: 0xB, pygame.K_v: 0xF,
}


def new_console(rom_path, trace, log_path):
    """Build a fresh machine + CPU with the font and ROM loaded (used for reset too)."""
    machine = Machine()
    load_font(machine.memory)
    load_rom(machine.memory, rom_path)

    cpu = CPU(machine)
    cpu.trace_enabled = trace
    if log_path:
        cpu.start_log(log_path)
    return machine, cpu


def fallback_draw(surface, display):
    """Simple drawing used until Person B's draw_screen() is in display.py."""
    surface.fill(BACKGROUND)
    for y, row in enumerate(display):
        for x, pixel in enumerate(row):
            if pixel:
                surface.fill(FOREGROUND, (x * SCALE, y * SCALE, SCALE, SCALE))


def main():
    parser = argparse.ArgumentParser(description="CHIP-8 console")
    parser.add_argument("rom", help="path to a .ch8 file")
    parser.add_argument("--ipf", type=int, default=DEFAULT_IPF,
                        help="instructions per frame (default 11)")
    parser.add_argument("--trace", action="store_true",
                        help="print PC, opcode and registers for every instruction")
    parser.add_argument("--log", metavar="FILE",
                        help="save every memory address used to a CSV file (week 3)")
    parser.add_argument("--seconds", type=float,
                        help="quit automatically after this many seconds of play")
    args = parser.parse_args()

    pygame.init()
    surface = pygame.display.set_mode((64 * SCALE, 32 * SCALE))
    clock = pygame.time.Clock()
    draw = draw_screen or fallback_draw

    machine, cpu = new_console(args.rom, args.trace, args.log)
    ipf = args.ipf
    paused = False
    running = True
    frames_played = 0
    max_frames = int(args.seconds * FPS) if args.seconds else None

    while running:
        # 1. Input
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_p:
                    paused = not paused
                elif event.key == pygame.K_n and paused:
                    # Step: run exactly one instruction and show it
                    cpu.trace_enabled = True
                    cpu.step()
                    cpu.trace_enabled = args.trace
                elif event.key == pygame.K_BACKSPACE:
                    cpu.stop_log()
                    machine, cpu = new_console(args.rom, args.trace, args.log)
                elif event.key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS):
                    ipf += 1
                elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    ipf = max(1, ipf - 1)
                elif event.key in KEY_MAP:
                    cpu.set_key(KEY_MAP[event.key], True)

            elif event.type == pygame.KEYUP and event.key in KEY_MAP:
                cpu.set_key(KEY_MAP[event.key], False)

        if not paused:
            # 2. Run this frame's instructions.
            #    step() returns False while FX0A waits for a key, so stop early.
            #    Display wait: the original CHIP-8 drew at most one sprite per
            #    frame, so the frame also ends right after a DXYN.
            cpu.drew_sprite = False
            for _ in range(ipf):
                if not cpu.step() or cpu.drew_sprite:
                    break

            # 3. Timers tick once per FRAME (60 Hz), never once per instruction
            cpu.tick_timers()

            # --seconds: stop after exactly that much play (pauses don't count)
            frames_played += 1
            if max_frames and frames_played >= max_frames:
                running = False

        # 4. Sound: beep while the sound timer is above zero
        if machine.sound_timer > 0 and not paused:
            start_beep()
        else:
            stop_beep()

        # 5. Draw, then wait so the loop runs at 60 FPS
        draw(surface, machine.display)
        state = "PAUSED  " if paused else ""
        pygame.display.set_caption(f"CHIP-8  {state}ipf={ipf}")
        pygame.display.flip()
        clock.tick(FPS)

    cpu.stop_log()
    stop_beep()
    pygame.quit()


if __name__ == "__main__":
    main()
