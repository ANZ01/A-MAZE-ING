import random

NORTH: int = 1
EAST: int = 2
SOUTH: int = 4
WEST: int = 8
ALL_WALLS: int = NORTH | EAST | SOUTH | WEST


DIRECTIONS: dict[int, tuple[int, int]] = {
    NORTH: (0, -1),
    EAST: (1, 0),
    SOUTH: (0, 1),
    WEST: (-1, 0)
}


OPPOSITE: dict[int, int] = {
    NORTH: SOUTH,
    SOUTH: NORTH,
    EAST: WEST,
    WEST: EAST
}


PATTERN_42: tuple[str, ...] = (
    "1010111",
    "1010001",
    "1110111",
    "0010100",
    "0010111"
)


class MazeGenerator:
    """Represent a Maze."""
    def __init__(
            self,
            width: int,
            height: int,
            entry: tuple[int, int],
            exit_pos: tuple[int, int],
            perfect: bool,
            seed: int | None = None,
    ) -> None:
        """Initialize the maze."""
        self.width = width
        self.height = height
        self.entry = entry
        self.exit_pos = exit_pos
        self.perfect = perfect
        self.seed = seed
        self.grid: list[list[int]] = [
            [ALL_WALLS for _ in range(self.width)]
            for _ in range(self.height)]
        self.rng = random.Random(seed)
        self.blocked: set[tuple[int, int]] = set()

    def in_bounds(self, x: int, y: int) -> bool:
        """Verify if the coordinates inserted are in bounds."""
        return 0 <= x < self.width and 0 <= y < self.height

    def get_neighbors(
        self, x: int, y: int,
    ) -> list[tuple[int, int, int]]:
        """Return all neighboring cells within the maze bounds."""
        neighbors: list[tuple[int, int, int]] = []
        for direction, (dx, dy) in DIRECTIONS.items():
            nx = x + dx
            ny = y + dy
            if self.in_bounds(nx, ny):
                neighbors.append((nx, ny, direction))
        return neighbors

    def has_wall(self, x: int, y: int, direction: int) -> bool:
        """Check if a cell has a wall in the given direction."""
        return bool(self.grid[y][x] & direction)

    def remove_wall(self, x: int, y: int, direction: int) -> None:
        """Remove the shared wall between two neighboring cells."""
        dx, dy = DIRECTIONS[direction]
        nx = x + dx
        ny = y + dy
        if not self.in_bounds(x, y):
            raise ValueError("Original cell out of bounds.")
        if not self.in_bounds(nx, ny):
            raise ValueError("Neighboring cells out of bounds.")
        opposite = OPPOSITE[direction]
        self.grid[y][x] &= ~direction
        self.grid[ny][nx] &= ~opposite

    def generate(self) -> None:
        """Generate a perfect maze using randomized DFS."""
        self.blocked = self.find_pattern_cells()
        if not self.blocked:
            print("Error: Unable to place the 42 pattern.")
        stack: list[tuple[int, int]] = [self.entry]
        visited: set[tuple[int, int]] = {self.entry}
        while stack:
            x, y = stack[-1]
            unvisited: list[tuple[int, int, int]] = []
            for nx, ny, direction in self.get_neighbors(x, y):
                if (nx, ny) not in visited and (nx, ny) not in self.blocked:
                    unvisited.append((nx, ny, direction))
            if unvisited:
                nx, ny, direction = self.rng.choice(unvisited)
                self.remove_wall(x, y, direction)
                visited.add((nx, ny))
                stack.append((nx, ny))
            else:
                stack.pop()

    def get_pattern_cells(
        self, start_x: int, start_y: int
    ) -> set[tuple[int, int]]:
        """Getting blocked cells forming the 42 pattern."""
        blocked: set[tuple[int, int]] = set()
        for y, row in enumerate(PATTERN_42):
            for x, cell in enumerate(row):
                if cell == "1":
                    blocked.add((start_x + x, start_y + y))
        return blocked

    def find_pattern_cells(self) -> set[tuple[int, int]]:
        """Find a suitable position for the 42 pattern."""
        pattern_width = len(PATTERN_42[0])
        pattern_height = len(PATTERN_42)
        for y in range(self.height - pattern_height + 1):
            for x in range(self.width - pattern_width + 1):
                blocked = self.get_pattern_cells(x, y)
                if (
                    self.entry not in blocked
                    and self.exit_pos not in blocked
                    and self.is_connected(blocked)
                ):
                    return blocked
        return set()

    def is_connected(
        self, blocked: set[tuple[int, int]]
    ) -> bool:
        """Check if all non-blocked cells are connected."""
        stack: list[tuple[int, int]] = [self.entry]
        visited: set[tuple[int, int]] = {self.entry}
        while stack:
            x, y = stack.pop()
            for nx, ny, _ in self.get_neighbors(x, y):
                if (nx, ny) not in visited and (nx, ny) not in blocked:
                    stack.append((nx, ny))
                    visited.add((nx, ny))
        return len(visited) == self.width * self.height - len(blocked)


if __name__ == "__main__":
    maze = MazeGenerator(15, 10, (0, 0), (14, 9), True, 42)
    maze.generate()

    print("Blocked cells:", len(maze.blocked))

    for row in maze.grid:
        print(" ".join("#" if cell == 15 else "." for cell in row))

    print("=== SMALL MAZE ===")
    small = MazeGenerator(5, 3, (0, 0), (4, 2), True, 42)
    small.generate()

    print("Blocked cells:", len(small.blocked))
