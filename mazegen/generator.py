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
        stack: list[tuple[int, int]] = [self.entry]
        visited: set[tuple[int, int]] = {self.entry}
        while stack:
            x, y = stack[-1]
            unvisited: list[tuple[int, int, int]] = []
            for nx, ny, direction in self.get_neighbors(x, y):
                if (nx, ny) not in visited:
                    unvisited.append((nx, ny, direction))
            if unvisited:
                nx, ny, direction = self.rng.choice(unvisited)
                self.remove_wall(x, y, direction)
                visited.add((nx, ny))
                stack.append((nx, ny))
            else:
                stack.pop()


if __name__ == "__main__":
    maze1 = MazeGenerator(5, 3, (0, 0), (4, 2), True, 42)
    maze2 = MazeGenerator(5, 3, (0, 0), (4, 2), True, 42)
    maze3 = MazeGenerator(5, 3, (0, 0), (4, 2), True, 43)

    maze1.generate()
    maze2.generate()
    maze3.generate()

    print(maze1.grid == maze2.grid)
    print(maze1.grid == maze3.grid)
