from collections import deque
from mazegen.generator import MazeGenerator, NORTH, WEST, EAST, SOUTH

DIRECTIONS_CHAR: dict[int, str] = {
    NORTH: "N",
    WEST: "W",
    EAST: "E",
    SOUTH: "S"
}


def solve_maze(maze: MazeGenerator) -> str:
    """Find the shortest path between entry and exit."""
    queue: deque[tuple[int, int]] = deque([maze.entry])
    visited: set[tuple[int, int]] = {maze.entry}
    parents: dict[tuple[int, int], tuple[int, int, int]] = {}
    while queue:
        x, y = queue.popleft()
        if (x, y) == maze.exit_pos:
            break
        for nx, ny, direction in maze.get_accessible_neighbors(x, y):
            if (nx, ny) not in visited:
                visited.add((nx, ny))
                parents[(nx, ny)] = x, y, direction
                queue.append((nx, ny))
    if maze.exit_pos not in visited:
        raise ValueError("No path found.")
    path: list[int] = []
    current = maze.exit_pos
    while current != maze.entry:
        x, y, direction = parents[current]
        path.append(direction)
        current = x, y
    path.reverse()
    return "".join(DIRECTIONS_CHAR[direction] for direction in path)
