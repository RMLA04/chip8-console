# CHIP-8 Console

COMP 3021 Computer Architecture, Fall 2026 – Final Project

## Team

- **Person A (CPU):** Adolat Gharibshoeva
- **Person B (Console / I/O):** Farahnoz Ahmadkhonova

## GitHub Repository

https://github.com/RMLA04/chip8-console

## 1. Installation

### Requirements

- Python 3.13 or compatible Python version.
- Pygame
- Matplotlib

Install dependencies:

```bash
python -m pip install pygame matplotlib
```

## 2. Running the Emulator

Run a game from the project root directory.

For example, Breakout:

```bash
python main.py roms/games/br8kout.ch8
```

Other available games:

```bash
python main.py roms/games/snake.ch8
python main.py roms/games/tank.ch8
python main.py roms/games/mastermind.ch8
python main.py roms/games/dodge.ch8
```

Run the IBM Logo test:

```bash
python main.py roms/tests/2-ibm-logo.ch8
```

Run the custom Team G 8XYF test:

```bash
python main.py tests/8xyf_test.ch8
```

Expected 8XYF results are documented in `tests/8xyf_test.txt`.

## 3. Keyboard Controls

### General CHIP-8 keypad mapping

The computer keyboard is mapped to the original 16-key CHIP-8 keypad as follows:

| CHIP-8 keypad | Computer keyboard |
|---|---|
| 1 2 3 C | 1 2 3 4 |
| 4 5 6 D | Q W E R |
| 7 8 9 E | A S D F |
| A 0 B F | Z X C V |

### Emulator controls

| Key | Action |
|---|---|
| P | Pause / resume |
| N | Execute one instruction while paused |
| Backspace | Reset the current game |
| + / - | Increase / decrease instructions per frame |
| Esc | Quit the emulator |

### Tank game controls

| Computer keyboard | Action |
|---|---|
| A / D | Adjust Player 1's shot |
| W / S | Adjust Player 2's shot |
| F | Fire |

## 4. Command-Line Options

### Instructions per frame

Change the number of instructions executed per frame:

```bash
python main.py roms/games/br8kout.ch8 --ipf 15
```

### CPU tracing

Enable instruction-by-instruction tracing:

```bash
python main.py roms/tests/2-ibm-logo.ch8 --trace
```

### Memory access logging

Save memory access information to a CSV file:

```bash
python main.py roms/games/br8kout.ch8 --log traces/br8kout.csv
```

### Automatic execution time limit

Stop the emulator automatically after a specified number of seconds:

```bash
python main.py roms/games/snake.ch8 --seconds 120
```

The time limit counts active play time; pauses do not count.

Options can be combined:

```bash
python main.py roms/games/snake.ch8 --ipf 15 --log analysis/snake.csv --seconds 120
```

## 5. Week 3 Cache Performance Analysis

The project includes a separate cache simulator that analyzes memory access traces collected from the games.

### Step 1: Generate cache simulation results

Run:

```bash
python analysis/run_cache_sweep.py
```

This evaluates different cache configurations using:

- Cache sizes: 16, 32, 64, 128, 256 and 512 bytes.
- Block sizes: 2, 4, 8 and 16 bytes.
- Associativity: 1-way, 2-way and 4-way.

The results are saved to:

`analysis/results_cache.csv`

### Step 2: Generate performance charts

Run:

```bash
python analysis/plot_cache_results.py
```

This generates six charts comparing miss rates against cache size and block size for Breakout, Snake and Tank.

The charts are saved in the `analysis/` directory.

### Step 3: Display the best cache configurations

Run:

```bash
python analysis/cache_summary.py
```

This calculates the best cache configurations and compares cache performance using Average Memory Access Time (AMAT).

The summary is saved to:

`analysis/best_cache_configs.csv`

### Step 4: Run an individual cache simulation

Example:

```bash
python analysis/cache_sim.py --trace analysis/br8kout.csv --size 128 --block 8 --ways 2
```

Run the built-in hand test:

```bash
python analysis/cache_sim.py --test
```

## 6. Tests

The project includes Python tests for CPU instructions, arithmetic, keyboard input, timers, sound, display and cycle counting.

Run the Team G custom instruction test:

```bash
python test_8xyf.py
```

Run the CPU cycle tests:

```bash
python test_cycles.py
```

The standalone CHIP-8 test program for 8XYF is located at:

`tests/8xyf_test.ch8`

Its expected results and instruction explanation are provided in:

`tests/8xyf_test.txt`

## 7. Project Structure

```text
chip8-console/
│
├── chip8/
│   ├── machine.py
│   ├── cpu.py
│   ├── loader.py
│   ├── display.py
│   ├── sound.py
│   └── trace.py
│
├── roms/
│   ├── games/
│   └── tests/
│
├── tests/
│   ├── 8xyf_test.ch8
│   └── 8xyf_test.txt
│
├── analysis/
│   ├── cache_sim.py
│   ├── run_cache_sweep.py
│   ├── plot_cache_results.py
│   ├── cache_summary.py
│   ├── results_cache.csv
│   ├── best_cache_configs.csv
│   └── performance charts
│
├── main.py
├── README.md
└── requirements.txt
```

## 8. Team G Custom Instruction

The project implements the additional instruction `8XYF`.

- `VX = VX / VY` using integer division.
- `VF = remainder`.
- If `VY = 0`, both `VX` and `VF` are set to `0xFF`.

The standalone CHIP-8 test program verifies normal division, exact division, division by zero and the special case where `X = F`.
