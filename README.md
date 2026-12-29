[![Python Tests](https://github.com/Kaushik-Daksh/Conways-game-of-life/actions/workflows/tests.yml/badge.svg)](https://github.com/Kaushik-Daksh/Conways-game-of-life/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![License](https://img.shields.io/badge/License-MIT-green)
# Conway's Game of Life

A Python implementation of **Conway's Game of Life** built with Pygame, featuring an interactive infinite grid, predefined patterns, simulation controls, zooming, panning, statistics, and a resizable/fullscreen window.

## Demo

![Conway's Game of Life Demo](assets/conway-demo.gif)


## About

Conway's Game of Life is a **cellular automaton** created by mathematician John Conway. It is a zero-player simulation in which the state of each cell evolves according to a set of rules based on its neighboring cells.

This project is my implementation of the simulation in Python using Pygame. It allows the user to interact with the grid, create custom cell patterns, run the simulation, and experiment with predefined patterns such as the Glider, Pulsar, and Gosper Glider Gun.

## Features

### Simulation

- ▶️ Play and pause the simulation
- ⚙️ Adjustable simulation speed
- 🧹 Clear the grid
- 📊 Display live population and generation statistics

### Interaction

- 🖱️ Draw and erase cells with the mouse
- 🖱️ Pan around the infinite grid
- 🔍 Zoom in and out
- 🪟 Resize and maximize the window
- ⛶ Toggle fullscreen with `F11`

### Customizable Rules

Experiment with different cellular automaton rules using the built-in rules editor.

- Press `R` to open the rules editor.
- Enter a rule string using the `B/S` notation.
- Press `Enter` to apply the new rules.
- Press `Esc` to cancel without applying changes.
- Clear the input and press `Enter` to restore the default Conway's Game of Life rules.

The active rule is displayed in the top-right corner of the simulation.

**Rule notation**

Rules use the format:

`B<number>/S<number>`

- `B` specifies the number of live neighbours required for a dead cell to become alive (birth).
- `S` specifies the number of live neighbours required for a live cell to remain alive (survival).
- Neighbour counts range from `0` to `8`, with duplicate counts and invalid characters rejected.
- The prefixes are case-insensitive. Short notation without `B` and `S` prefixes is also accepted.

**Examples**

| Rule      | Description                                            |
| --------- | ------------------------------------------------------ |
| `B3/S23`  | Standard Conway's Game of Life                         |
| `B36/S23` | HighLife                                               |
| `B3/S0`   | Cells survive only when they have zero live neighbours |

**Special cases**

- `S0` is supported, allowing isolated live cells to survive.
- `B0` is rejected because the simulation uses an unbounded sparse grid, where zero-neighbour births would require special handling.
- Invalid rules display an error and are not applied.
- Empty birth or survival sets are supported.

### Patterns

Includes several predefined patterns:

- 🚀 Glider
- 💫 Pulsar
- 🏭 Gosper Glider Gun
- 🧩 Interactive pattern library with previews

### Simulation State Export & Import

Save an ongoing simulation to a JSON file and resume it later:

- Press `E` to open the export prompt, enter a file path (defaults to `simulation_state.json`), and press `Enter` to save.
- Press `I` to open the import prompt, enter a saved file path, and press `Enter` to restore the living cells, generation counter, peak population, and rules (pausing the simulation so you can inspect it before resuming).
- Invalid, missing, or incompatible files display an inline error message without crashing or modifying the current board.

**File format (version 1)**

```json
{
  "format": "conway-simulation-state",
  "version": 1,
  "generation": 42,
  "peak": 120,
  "rules": "B3/S23",
  "cells": [[0, 1], [1, 2], [2, 0], [2, 1], [2, 2]]
}
```

- `format` (required): must be `"conway-simulation-state"`.
- `version` (required): schema version (`1`).
- `generation` (required): non-negative integer generation counter.
- `cells` (required): list of `[row, col]` integer coordinates of living cells.
- `peak` (optional): non-negative integer peak population (defaults to live cell count).
- `rules` (optional): `B/S` rule string (defaults to `"B3/S23"`).

## Controls

| Key / Action | Function |
|---|---|
| `Space` | Play / Pause |
| `N` | Advance one generation while paused |
| `P` | Restore the previous generation while paused |
| `C` | Clear the board |
| `[` / `]` | Decrease / increase simulation speed |
| `-` / `+` | Zoom out / in |
| `S` | Show / hide statistics |
| `L` | Open / close pattern library |
| `R` | Open the custom rules editor |
| `E` | Export current simulation state to JSON |
| `I` | Import saved simulation state from JSON |
| `F11` | Toggle fullscreen |
| `Left Click` | Draw / erase cells |
| `Middle Drag` | Pan around the grid |
| `Right Drag` | Pan around the grid |
| `Esc` | Close menus / cancel pattern |

Each press moves one generation and leaves the simulation paused. You can
step back through the last 16 generations, including updates made during
play. **P** restores the cells, generation counter, and peak population.
It does nothing when no earlier generation is available.

Editing or clearing the board, placing a pattern, changing the rules, or
resizing the window clears history. To bound memory, advancing from a board
with more than 4,096 live cells clears history instead of saving that board.

### Pattern Selection

| Key | Pattern |
|---|---|
| `1` | Glider |
| `2` | Pulsar |
| `3` | Gosper Glider Gun |

## Requirements

- Python 3
- Pygame

### Installation

Install Pygame using:

```bash
pip install pygame
```

### Running the Project

Run the following command from the project folder:

```bash
python conway.py
```

## Running Tests

This project uses [pytest](https://pytest.org/) for automated testing of the simulation logic and the keyboard controls.

### Install the development dependencies

This installs both Pygame and pytest:

```bash
python -m pip install -r requirements-dev.txt
```

### Run the test suite

From the root directory of the repository, execute:

```bash
python -m pytest -v
```

The tests cover:

- Cell birth and survival rules.
- Underpopulation and overpopulation.
- Still-life patterns.
- Oscillators such as the Blinker.
- Spaceship patterns such as the Glider.
- Empty world behaviour.
- Keyboard controls: pause/resume, clear board, speed and zoom limits, stats and library toggles, pattern selection, and Esc.
- Pattern stamping, the predefined patterns (glider movement, pulsar period, Gosper gun growth) and screen-to-grid coordinate conversion.

All tests are located in the `tests/` directory.

## Project Structure

```text
Conways-game-of-life/
├── conway.py        # Entry point and main event loop
├── simulation.py    # Game of Life rules (pure logic, no pygame)
├── patterns.py      # Predefined patterns (Glider, Pulsar, Gosper Gun)
├── viewport.py      # Screen <-> grid coordinate maths
├── ui.py            # Drawing and keyboard handling
├── config.py        # Window sizes and colours
├── tests/           # pytest tests for simulation, patterns, viewport and controls
├── requirements-dev.txt  # Pygame + pytest for development
├── assets/          # Demo GIF
├── CONTRIBUTING.md  # How to contribute
├── README.md        # Project documentation
└── .gitignore       # Files ignored by Git
```

## How It Works

The simulation uses a set of live cell coordinates rather than storing a fixed-size grid. This allows the board to behave like an infinite grid and lets the user pan around the simulation.

For each generation, the program:

1. Finds the neighboring cells around every live cell.
2. Counts how many live neighbors each cell has.
3. Applies the current birth and survival rules:
   - By default a live cell survives with 2 or 3 live neighbors (S23).
   - By default a dead cell becomes alive with exactly 3 live neighbors (B3).
   - Press `R` to enter custom rules such as `B36/S23` (HighLife), then
     press `Enter` to apply them. Press `Esc` to cancel or clear the input
     and press `Enter` to reset to the standard `B3/S23` rules.
   - `S0` (isolated cell survival) is supported; `B0` is rejected on this unbounded grid.
   - Invalid rules show an error and are not applied.
4. Replaces the current generation with the newly calculated generation.
5. Updates the display and statistics.

The simulation is implemented using Python and Pygame, with the rendering, user input, camera movement, zooming, and simulation logic handled within the program.

## Future Improvements

- Improve performance when simulating very large populations
- Add the ability to save and load custom patterns
- Add more predefined patterns
- Add additional simulation and visualization options