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


if __name__ == "__main__":
    maze = MazeGenerator(5, 3, (0, 0), (4, 2), True, 42)

    print("=== INITIAL GRID ===")
    for row in maze.grid:
        print(row)

    print("=== BOUNDS ===")
    print(maze.in_bounds(0, 0))
    print(maze.in_bounds(5, 3))

    print("=== NEIGHBORS ===")
    print(maze.get_neighbors(0, 0))

    print("=== REMOVE WALL ===")
    maze.remove_wall(0, 0, EAST)
    for row in maze.grid:
        print(row)

    print("=== CHECK WALLS ===")
    print(maze.has_wall(0, 0, EAST))
    print(maze.has_wall(1, 0, WEST))

    print("=== REMOVE SAME WALL AGAIN ===")
    maze.remove_wall(0, 0, EAST)
    print(maze.grid[0])

    print("=== INVALID WALL REMOVAL ===")
    try:
        maze.remove_wall(0, 0, NORTH)
    except ValueError as error:
        print(f"Error: {error}")
