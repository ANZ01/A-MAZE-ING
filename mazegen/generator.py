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
    "100101111",
    "100100001",
    "100100001",
    "111101111",
    "000101000",
    "000101000",
    "000101111",
)

SMALL_PATTERN_42: tuple[str, ...] = (
    "1010111",
    "1010001",
    "1110111",
    "0010100",
    "0010111",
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
        """Generate a perfect maze or non-perfect maze."""
        self.grid = [
            [ALL_WALLS for _ in range(self.width)]
            for _ in range(self.height)
        ]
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
        if self.perfect is False:
            removed_walls = self.braid_maze()
            removed_walls = self.ensure_cycles(removed_walls)
            if removed_walls < 2:
                raise ValueError(
                    "Maze requires at least two cycles."
                )

    def get_pattern_cells(
        self,
        start_x: int,
        start_y: int,
        pattern: tuple[str, ...] = PATTERN_42,
    ) -> set[tuple[int, int]]:
        """Return blocked cells forming the selected 42 pattern."""
        blocked: set[tuple[int, int]] = set()

        for y, row in enumerate(pattern):
            for x, cell in enumerate(row):
                if cell == "1":
                    blocked.add((start_x + x, start_y + y))

        return blocked

    def find_pattern_cells(self) -> set[tuple[int, int]]:
        """Find a suitable position and size for the 42 pattern."""
        protected = self.get_protected_cells()
        best_blocked: set[tuple[int, int]] = set()
        min_dead_ends = self.width * self.height + 1

        for pattern in (PATTERN_42, SMALL_PATTERN_42):
            pattern_width = len(pattern[0])
            pattern_height = len(pattern)

            for y in range(self.height - pattern_height + 1):
                for x in range(self.width - pattern_width + 1):
                    blocked = self.get_pattern_cells(x, y, pattern)

                    if (
                        blocked.isdisjoint(protected)
                        and self.is_connected(blocked)
                    ):
                        if self.perfect:
                            return blocked

                        dead_ends = self.count_forced_dead_ends(
                            blocked
                        )

                        if dead_ends == 0:
                            return blocked

                        if dead_ends < min_dead_ends:
                            min_dead_ends = dead_ends
                            best_blocked = blocked

        return best_blocked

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

    def count_openings(self, x: int, y: int) -> int:
        """Count the open passages of a cell."""
        count = 0
        for direction in DIRECTIONS:
            if not self.has_wall(x, y, direction):
                count += 1
        return count

    def get_removable_walls(
        self, x: int, y: int
    ) -> list[tuple[int, int, int]]:
        """Return potentially removable walls of a cell."""
        removable: list[tuple[int, int, int]] = []
        if (x, y) in self.blocked:
            return removable
        for nx, ny, direction in self.get_neighbors(x, y):
            if (nx, ny) not in self.blocked and self.has_wall(x, y, direction):
                removable.append((nx, ny, direction))
        return removable

    def is_open_square(self, x: int, y: int) -> bool:
        """Check if a 3x3 area is completely open."""
        if not self.in_bounds(x, y):
            return False
        if not self.in_bounds(x + 2, y + 2):
            return False
        for cy in range(y, y + 3):
            for cx in range(x, x + 3):
                if cx < x + 2 and self.has_wall(cx, cy, EAST):
                    return False
                if cy < y + 2 and self.has_wall(cx, cy, SOUTH):
                    return False
        return True

    def has_open_square(self) -> bool:
        """Check if the maze contains an open 3x3 area."""
        for row in range(self.height - 2):
            for col in range(self.width - 2):
                if self.is_open_square(col, row):
                    return True
        return False

    def try_remove_wall(
        self, x: int, y: int, direction: int
    ) -> bool:
        """Remove a candidate wall if no open 3x3 area is created."""
        dx, dy = DIRECTIONS[direction]
        nx = x + dx
        ny = y + dy
        original = self.grid[y][x]
        neighbor = self.grid[ny][nx]
        self.remove_wall(x, y, direction)
        if self.has_open_square():
            self.grid[y][x] = original
            self.grid[ny][nx] = neighbor
            return False
        return True

    def get_protected_cells(self) -> set[tuple[int, int]]:
        """Return cells that must remain accessible."""
        protected: set[tuple[int, int]] = {self.entry, self.exit_pos}
        if not self.perfect:
            protected.update({
                (self.width // 2, self.height // 2),
                (0, 0),
                (0, self.height - 1),
                (self.width - 1, 0),
                (self.width - 1, self.height - 1)
            })
        return protected

    def get_dead_ends(self) -> list[tuple[int, int]]:
        """Return all dead-end cells in the maze."""
        dead_ends: list[tuple[int, int]] = []
        for y in range(self.height):
            for x in range(self.width):
                if (
                    (x, y) not in self.blocked
                    and self.count_openings(x, y) == 1
                ):
                    dead_ends.append((x, y))
        return dead_ends

    def braid_maze(self) -> int:
        """Reduce dead ends and return the number of walls removed."""
        removed_walls = 0
        dead_ends = self.get_dead_ends()
        self.rng.shuffle(dead_ends)
        for x, y in dead_ends:
            if self.count_openings(x, y) != 1:
                continue
            removable_walls = self.get_removable_walls(x, y)
            self.rng.shuffle(removable_walls)
            for _, _, direction in removable_walls:
                if self.try_remove_wall(x, y, direction):
                    removed_walls += 1
                    break
        return removed_walls

    def ensure_cycles(self, removed_walls: int) -> int:
        """Ensure at least two independent cycles when possible."""
        if removed_walls >= 2:
            return removed_walls
        for y in range(self.height):
            for x in range(self.width):
                removable_walls = self.get_removable_walls(x, y)
                for _, _, direction in removable_walls:
                    if self.try_remove_wall(x, y, direction):
                        removed_walls += 1
                        if removed_walls >= 2:
                            return removed_walls
        return removed_walls

    def count_forced_dead_ends(
        self, blocked: set[tuple[int, int]]
    ) -> int:
        """Count geometrically unavoidable dead ends."""
        unavoidable = 0
        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in blocked:
                    continue
                neighbor = 0
                for nx, ny, _ in self.get_neighbors(x, y):
                    if (nx, ny) not in blocked:
                        neighbor += 1
                if neighbor < 2:
                    unavoidable += 1
        return unavoidable

    def get_accessible_neighbors(
        self, x: int, y: int
    ) -> list[tuple[int, int, int]]:
        """Return neighboring cells reachable through open passages."""
        neighbor: list[tuple[int, int, int]] = []
        for nx, ny, direction in self.get_neighbors(x, y):
            if not self.has_wall(x, y, direction):
                neighbor.append((nx, ny, direction))
        return neighbor
