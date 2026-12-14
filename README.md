
# CHIP-8 Console

COMP 3021 Computer Architecture, Fall 2026 – Final Project

## Team
- Person A (CPU): Adolat Gharibshoeva
- Person B (Console / I/O): Farahnoz Ahmadkhonova

## How to run

### 1. Install Python

Python 3.13 or a compatible Python version is required.

### 2. Install dependencies

Open a terminal in the project directory and run:

```bash
python -m pip install pygame
```

### 3. Run a game

For example, to run Breakout:

```bash
python main.py roms/games/br8kout.ch8
```

You can also run other games:

```bash
python main.py roms/games/snake.ch8
python main.py roms/games/tank.ch8
```

### 4. Keyboard controls

**Tank game controls**

The Tank ROM uses the following controls:

| Computer keyboard | Action |
|---|---|
| A / D | Adjust Player 1's shot |
| W / S | Adjust Player 2's shot |
| F | Fire |


### 5. Optional command-line arguments

Set the number of instructions executed per frame:

```bash
python main.py roms/games/br8kout.ch8 --ipf 15
```

Enable CPU tracing:

```bash
python main.py roms/games/br8kout.ch8 --trace
```

Save memory access logs:

```bash
python main.py roms/games/br8kout.ch8 --log traces/br8kout.csv
```

## Project structure

- `chip8/machine.py` – machine state (memory, registers, timers, screen, keys)
- `chip8/cpu.py` – fetch, decode, execute
- `chip8/loader.py` – font and ROM loading
- `chip8/display.py` – graphical screen output
- `chip8/sound.py` – sound generation
- `chip8/trace.py` – trace / debug mode
- `roms/` – test programs and games
- `tests/` – extra instruction test programs
- `analysis/` – Week 3 performance analysis
