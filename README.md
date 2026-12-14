# CHIP-8 Console

COMP 3021 Computer Architecture, Fall 2026 – Final Project

## Team

- **Person A (CPU):** Adolat Gharibshoeva
- **Person B (Console / I/O):** Farahnoz Ahmadkhonova
- **Performance analysis (shared):** Adolat (instruction counts, CPI, pipeline), Farahnoz (cache simulator, AMAT)

## Submission contents

| Item | Location |
|---|---|
| Emulator source code | `chip8/`, `main.py` |
| Performance report (5 pages) | `report/Team G performance report.pdf` (and `.docx`) |
| Extra instruction test program (8XYF) | `tests/8xyf_test.ch8`, explained in `tests/8xyf_test.txt` |
| Arcade Day poster | `poster/CHIP8_Arcade_Day_Poster.pdf` |
| Web version (bonus) | `web/index.html` |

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

### Game controls

| Game | How to start | Keys |
|---|---|---|
| Br8kout | Starts by itself | A = paddle left, D = paddle right |
| Snake | Press W, A, S or D | W = up, A = left, S = down, D = right |
| Tank | Press F | A / D = Player 1's shot, W / S = Player 2's shot, F = fire |
| Dodge | Press any key | A = left, D = right |
| Mastermind | Any key for the rules, S to start | W / S = choose row, A / D = choose symbol, R = random first column, V = submit guess, 4 = rules |

Only Tank and Mastermind use sound; Br8kout, Snake and Dodge never set the sound timer.

### Test program controls

| Test program | Keys |
|---|---|
| `5-quirks.ch8` | Press 1 to choose the CHIP-8 platform |
| `6-keypad.ch8` | 1 = EX9E test, 2 = EXA1 test, 3 = FX0A test |
| `7-beep.ch8` | Hold C (keypad B) to beep |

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

## 5. Week 3 Performance Analysis

The three games analysed are Br8kout, Snake and Tank. Each trace in `analysis/` (`br8kout.csv`, `snake.csv`, `tank.csv`) was recorded during 2 minutes of play:

```bash
python main.py roms/games/br8kout.ch8 --log analysis/br8kout.csv --seconds 120
```

Each line holds the PC, the opcode, and every memory address the instruction read or wrote (including the 2-byte fetch).

### Instruction counts, CPI and pipeline (Person A)

```bash
python analysis/cpi_pipeline.py analysis/br8kout.csv analysis/snake.csv analysis/tank.csv
```

This counts instructions in three groups (arithmetic/logic, data transfer, control), computes CPI and CPU time with the brief's cycle costs and a 1 MHz clock, and estimates a 5-stage pipeline (2 lost cycles per taken jump or skip, 1 stall per load-use). The cycle costs come from `instruction_cycles()` in `chip8/cpu.py`, so the emulator and the analysis always agree.

Outputs: `analysis/results_cpi.csv`, `analysis/instruction_mix.png`, `analysis/cpi.png`.

### Cache simulation (Person B)

The project includes a separate cache simulator that analyzes the memory access traces collected from the games.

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

Check every rule from the brief's instruction table (16 checks):

```bash
python test_spec.py
```

Check DXYN drawing, clipping and collisions:

```bash
python test_draw.py
```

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

The emulator also passes the Timendus test programs in `roms/tests/`: IBM logo, corax+, flags, quirks (6/6) and keypad.

## 7. Web Version (bonus)

`web/index.html` is the same emulator ported to JavaScript. It runs in any browser, including on a phone, with nothing to install: open the file, or use the shared link.

- All five games, the test programs and the 8XYF test are built in, and any `.ch8` file can be loaded.
- Keyboard controls as above, plus an on-screen keypad for phones.
- A "How to play" box shows each game's start key and controls, and outlines the keys it uses on the keypad.
- A live CPU panel shows PC, I, SP, the timers and V0 to VF while a game runs.
- It follows the same rules as the Python emulator. Run on the same 12 programs with the same random numbers, both emulators produced identical screens and registers.

## 8. Project Structure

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
│   ├── br8kout.csv, snake.csv, tank.csv   (traces)
│   ├── cpi_pipeline.py
│   ├── results_cpi.csv
│   ├── cache_sim.py
│   ├── run_cache_sweep.py
│   ├── plot_cache_results.py
│   ├── cache_summary.py
│   ├── results_cache.csv
│   ├── best_cache_configs.csv
│   └── performance charts
│
├── web/
│   └── index.html
│
├── report/
│   ├── Team G performance report.pdf
│   └── Team G performance report.docx
│
├── poster/
│   └── CHIP8_Arcade_Day_Poster.pdf
│
├── test_*.py
├── main.py
├── variant.md
├── README.md
└── requirements.txt
```

## 9. Team G Custom Instruction

The project implements the additional instruction `8XYF`.

- `VX = VX / VY` using integer division.
- `VF = remainder`.
- If `VY = 0`, both `VX` and `VF` are set to `0xFF`.

The standalone CHIP-8 test program verifies normal division (17 / 5 and 200 / 7), division by zero (200 / 0) and the special case where `X = F`. It shows `003 002`, `255 255`, `028 004` and `001` on screen.
