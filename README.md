*This project has been created as part of the 42 curriculum by dmaurici.*

# A-Maze-ing

## Description

A-Maze-ing is a Python application that generates, solves, exports and displays randomly generated mazes based on a configuration file.

The project supports two generation modes:

- **Perfect maze:** a fully connected maze without cycles, where exactly one path exists between any two accessible cells.
- **Non-perfect maze:** a maze containing multiple independent cycles, designed to reduce dead ends and provide a Pac-Man-style layout.

The application uses a randomized Depth-First Search (DFS) algorithm for maze generation and Breadth-First Search (BFS) to find the shortest path between the entry and exit.

When a valid position is available, a pattern representing the number 42 is included in the maze.

The project also provides an interactive terminal interface and a reusable Python package called `mazegen`.

## Instructions

### Requirements

- Python 3.10 or higher
- pip
- Make

### Installation

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the project dependencies:

```bash
make install
```

### Execution

Run the application using the default configuration:

```bash
make run
```

Alternatively, provide a custom configuration file:

```bash
python3 a_maze_ing.py config.txt
```

### Interactive menu

The interactive interface provides the following options:

1. Generate a new maze.
2. Show or hide the shortest path.
3. Change the wall color.
4. Exit the application.

### Makefile commands

| Command | Description |
|---|---|
| `make install` | Install project dependencies. |
| `make run` | Run the application. |
| `make debug` | Run the application with the Python debugger. |
| `make clean` | Remove temporary files and caches. |
| `make lint` | Run Flake8 and Mypy checks. |
| `make lint-strict` | Run stricter static type checks. |
| `make package` | Build the reusable Python package. |
## Configuration

The application reads a configuration file containing `KEY=VALUE` pairs. Empty lines and lines starting with `#` are ignored.

### Configuration parameters

| Key | Type | Required | Description |
|---|---|---|---|
| `WIDTH` | Integer | Yes | Number of maze columns. |
| `HEIGHT` | Integer | Yes | Number of maze rows. |
| `ENTRY` | Coordinates | Yes | Starting cell in `x,y` format. |
| `EXIT` | Coordinates | Yes | Destination cell in `x,y` format. |
| `OUTPUT_FILE` | String | Yes | Path to the generated output file. |
| `PERFECT` | Boolean | Yes | Selects perfect or non-perfect generation. |
| `SEED` | Integer | No | Controls random generation reproducibility. |

### Configuration example

```ini
# Maze configuration
WIDTH=15
HEIGHT=10
ENTRY=0,0
EXIT=14,9
OUTPUT_FILE=maze.txt
PERFECT=True
SEED=42
```

Coordinates are zero-indexed, with `(0,0)` representing the top-left cell. The x-coordinate increases towards the right, and the y-coordinate increases downwards.

Maze dimensions must be positive integers. Entry and exit coordinates must be different and within the maze boundaries.

The `PERFECT` parameter accepts `True` or `False`.

Providing the same seed and configuration to independent generator instances produces identical initial mazes. When no seed is provided, the random number generator is initialized automatically.

## Output Format

The generated maze is exported to a text file using hexadecimal wall encoding.

Each cell is represented by a hexadecimal digit between `0` and `F`. Its four bits represent the presence or absence of walls.

| Direction | Binary | Decimal | Hexadecimal |
|---|---|---|---|
| North | 0001 | 1 | 1 |
| East | 0010 | 2 | 2 |
| South | 0100 | 4 | 4 |
| West | 1000 | 8 | 8 |

A set bit represents a closed wall, while an unset bit represents an open passage.

For example:

- `0`: all walls are open.
- `5`: North and South walls are closed.
- `A`: East and West walls are closed.
- `F`: all four walls are closed.

The output file contains:

1. The hexadecimal maze grid, with one line per row.
2. An empty line.
3. The entry coordinates.
4. The exit coordinates.
5. The shortest path using the characters `N`, `E`, `S` and `W`.

### Output example

For a 2×2 maze:

```text
D3
D6

0,0
1,1
ES
```

The shortest path moves East and then South to reach the exit.

The output file is updated whenever a new maze is generated through the interactive menu.

## Algorithms

### Maze generation — Randomized Depth-First Search (DFS)

The maze generation algorithm starts with a grid where every cell has four closed walls.

The algorithm follows these steps:

1. Initialize the grid and identify the blocked cells forming the 42 pattern.
2. Start from the entry cell and mark it as visited.
3. Find neighboring cells that have not been visited and are not blocked.
4. Randomly select an available neighbor.
5. Remove the shared wall between the current cell and the selected neighbor.
6. Mark the neighbor as visited and push it onto the stack.
7. Backtrack when no unvisited neighbors remain.
8. Continue until the stack is empty.

DFS was selected because it is relatively simple to implement, produces connected mazes without cycles and supports randomized generation.

An iterative implementation using a stack was preferred over recursion to avoid Python's recursion depth limitations.

### Non-perfect maze generation

Non-perfect mazes are generated by modifying an initially perfect maze.

The generator identifies dead ends and attempts to remove additional walls between accessible neighboring cells.

Each wall removal creates an additional independent cycle. Candidate removals are rejected if they create a completely open 3×3 area.

If necessary, additional walls are removed to ensure that the maze contains at least two independent cycles.

### The 42 pattern

The number 42 is represented by fully closed cells that are excluded from the generation algorithm.

Two pattern sizes are supported:

- A larger 9×7 pattern containing 29 blocked cells.
- A smaller 7×5 pattern containing 20 blocked cells.

The generator searches for a valid position while preserving connectivity and protecting the entry and exit cells.

In non-perfect mode, the four corners and the center cell are also protected. Pattern positions are evaluated to minimize geometrically unavoidable dead ends.

If neither pattern can be placed safely, the application displays an error message and continues generating the maze without the pattern.

### Maze solving — Breadth-First Search (BFS)

Breadth-First Search is used to calculate the shortest path between the entry and exit.

The algorithm uses a queue to explore accessible cells in increasing order of distance from the entry.

A dictionary stores the parent cell and movement direction of each discovered cell.

Once the exit is reached, the path is reconstructed by following the stored parents backwards from the exit to the entry.

BFS was selected because every movement between neighboring cells has the same cost, guaranteeing a shortest path in an unweighted graph.

### Bitwise operations

Each cell stores its walls as a four-bit integer.

Bitwise operations allow the generator to represent and modify walls efficiently.

- `&` checks whether a wall is present.
- `|` combines wall values.
- `~` inverts the bits of a wall value.
- `&= ~` removes a specific wall.

When a wall is removed, the corresponding opposite wall of the neighboring cell is also removed to maintain consistency.

## Reusable Package

The maze generation and solving logic is available as a standalone Python package named `mazegen`.

The package can be reused independently of the configuration parser, terminal renderer and file exporter.

### Package structure

```text
mazegen/
├── __init__.py
├── generator.py
└── solver.py
```

### Building the package

```bash
make package
```

### Installing the package

```bash
python3 -m pip install mazegen-1.0.0-py3-none-any.whl
```

### Usage example

```python
from mazegen import MazeGenerator, solve_maze

maze = MazeGenerator(
    width=15,
    height=10,
    entry=(0, 0),
    exit_pos=(14, 9),
    perfect=True,
    seed=42,
)

maze.generate()

path = solve_maze(maze)

print(maze.grid)
print(path)
```

### Constructor parameters

| Parameter | Type | Description |
|---|---|---|
| `width` | `int` | Number of columns. |
| `height` | `int` | Number of rows. |
| `entry` | `tuple[int, int]` | Starting coordinates. |
| `exit_pos` | `tuple[int, int]` | Destination coordinates. |
| `perfect` | `bool` | Selects the generation mode. |
| `seed` | `int \| None` | Optional random seed. |

When using the package directly, the caller is responsible for providing valid dimensions and coordinates.

### Accessing the generated maze

The generated maze is stored in `maze.grid` as a two-dimensional list of integers.

Individual cells can be accessed using:

```python
cell = maze.grid[y][x]
```

The blocked cells forming the 42 pattern are available through:

```python
maze.blocked
```

The presence of a specific wall can be checked using:

```python
from mazegen.generator import NORTH

has_north_wall = maze.has_wall(0, 0, NORTH)
```

The shortest path is returned by `solve_maze()` as a string containing the movement directions `N`, `E`, `S` and `W`.

### License

The reusable package is distributed under the MIT License. See `LICENSE.md` for further information.

## Project Management

### Team and responsibilities

This project was developed individually by `dmaurici`.

All project responsibilities were handled by a single developer, including:

- Project planning and architecture.
- Configuration parsing and validation.
- Maze generation and solving.
- File exporting and terminal visualization.
- Package development and distribution.
- Testing, debugging and documentation.

### Planning and development

The project was divided into twelve development stages:

1. Project setup.
2. Configuration parser.
3. Maze representation and wall operations.
4. Perfect maze generation.
5. Integration of the 42 pattern.
6. Non-perfect maze generation.
7. Shortest path solving.
8. File exporting.
9. Interactive terminal visualization.
10. Application integration and reusable package.
11. Testing and validation.
12. Documentation and final preparation.

The initial development plan was adjusted throughout the project according to technical difficulties and testing results.

Additional time was allocated to non-perfect maze generation, particularly to reducing dead ends and improving the placement of the 42 pattern.

### What worked well

- Dividing the application into independent modules.
- Implementing and testing each component before integration.
- Using bitwise operations for compact wall representation.
- Using seeded random generation to reproduce results.
- Applying automated tests to detect regressions.
- Using static analysis throughout development.

### Challenges and improvements

One of the main challenges was generating non-perfect mazes with few dead ends while preserving connectivity and the 42 pattern.

The original pattern geometry created unavoidable dead ends in some configurations. This was improved by introducing a larger pattern and maintaining the smaller pattern as a fallback.

Possible future improvements include:

- Optimizing pattern placement for larger mazes.
- Optimizing the detection of completely open 3×3 areas.
- Improving direct parameter validation in the reusable package.
- Supporting additional maze generation algorithms.
- Adding graphical visualization and generation animations.

### Tools used

- Python
- Git
- Make
- Flake8
- Mypy
- unittest
- setuptools
- Python build

## Testing and Validation

The project was validated using automated unit tests, integration tests and stress tests.

The local test suite contains 35 test methods covering:

- Configuration parsing and invalid input handling.
- Maze dimensions and boundary conditions.
- Wall consistency and connectivity.
- Placement of the 42 pattern.
- Perfect and non-perfect maze properties.
- Shortest path validity and optimality.
- Hexadecimal file exporting.
- Seed reproducibility and maze regeneration.
- Stress testing across multiple configurations.

All 35 test methods passed during local validation.

## Advanced Features

The non-perfect maze generator includes a dead-end reduction mechanism that attempts to remove unnecessary dead ends while preserving the maze constraints.

The implementation also evaluates alternative pattern sizes and positions to reduce geometrically unavoidable dead ends.

Zero dead ends were achieved in several tested configurations. However, this result is not guaranteed for every possible maze configuration.

## Resources

### Python documentation

- Python language documentation: https://docs.python.org/3/
- Random number generation: https://docs.python.org/3/library/random.html
- Collections and deque: https://docs.python.org/3/library/collections.html
- Typing: https://docs.python.org/3/library/typing.html
- Unit testing: https://docs.python.org/3/library/unittest.html

### Algorithms and technical references

- Depth-First Search: https://en.wikipedia.org/wiki/Depth-first_search
- Breadth-First Search: https://en.wikipedia.org/wiki/Breadth-first_search
- Maze generation algorithms: https://en.wikipedia.org/wiki/Maze_generation_algorithm
- Python packaging: https://packaging.python.org/
- PEP 8: https://peps.python.org/pep-0008/
- PEP 257: https://peps.python.org/pep-0257/

### Artificial Intelligence Usage

ChatGPT was used as a development assistant throughout the project.

AI assistance was used for:

- Breaking down the project requirements into development stages.
- Explaining algorithms, data structures and Python concepts.
- Providing implementation guidance and code examples.
- Reviewing code and identifying potential errors.
- Suggesting improvements to maze generation and pattern placement.
- Generating automated test cases and debugging strategies.
- Assisting with project documentation and evaluation preparation.

AI-generated suggestions and code were integrated, executed and tested during development.

The developer remains responsible for the submitted implementation and for understanding and explaining its behavior during evaluation.