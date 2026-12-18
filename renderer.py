from mazegen.generator import MazeGenerator, NORTH, SOUTH, EAST, WEST
from mazegen.solver import solve_maze
from exporter import export_maze

WALL_COLORS: tuple[str, ...] = (
    "\033[37m",  # WHITE
    "\033[31m",  # RED
    "\033[32m",  # GREEN
    "\033[34m",  # BLUE
    "\033[36m",  # CYAN
    "\033[33m"  # YELLOW
)


RESET = "\033[0m"


def color_walls(line: str, color: str) -> str:
    """Apply ANSI color to maze walls."""
    result = ""
    for char in line:
        if char in "+-|":
            result += color + char + RESET
        else:
            result += char
    return result


def get_path_cells(
    maze: MazeGenerator,
    path: str
) -> set[tuple[int, int]]:
    """Return all cells belonging to the shortest path."""
    x, y = maze.entry
    path_cells: set[tuple[int, int]] = {maze.entry}
    for char in path:
        if char == "N":
            y -= 1
        if char == "E":
            x += 1
        if char == "S":
            y += 1
        if char == "W":
            x -= 1
        path_cells.add((x, y))
    return path_cells


def get_cell_content(
    maze: MazeGenerator,
    x: int,
    y: int,
    path_cells: set[tuple[int, int]]
) -> str:
    """Return the visual content of a maze cell."""
    if (x, y) == maze.entry:
        return " E "
    if (x, y) == maze.exit_pos:
        return " S "
    if (x, y) in maze.blocked:
        return "###"
    if (x, y) in path_cells:
        return " . "
    return "   "


def render_maze(
    maze: MazeGenerator,
    path: str = "",
    show_path: bool = False,
    wall_color: str = WALL_COLORS[0]
) -> None:
    """Display the maze in the terminal."""
    path_cells = get_path_cells(maze, path) if show_path else set()
    for y in range(maze.height):
        top = ""
        for x in range(maze.width):
            if maze.has_wall(x, y, NORTH):
                top += "+---"
            else:
                top += "+   "
        top += "+"
        print(color_walls(top, wall_color))
        mid = ""
        for x in range(maze.width):
            content = get_cell_content(maze, x, y, path_cells)
            if maze.has_wall(x, y, WEST):
                mid += "|" + content
            else:
                mid += " " + content
        if maze.has_wall(maze.width - 1, y, EAST):
            mid += "|"
        else:
            mid += " "
        print(color_walls(mid, wall_color))
    bot = ""
    for x in range(maze.width):
        if maze.has_wall(x, maze.height - 1, SOUTH):
            bot += "+---"
        else:
            bot += "+   "
    bot += "+"
    print(color_walls(bot, wall_color))


def interactive_menu(
    maze: MazeGenerator,
    output_file: str
) -> None:
    """Display the interactive maze menu."""
    show_path = False
    color_index = 0
    path = solve_maze(maze)
    while True:
        render_maze(maze, path, show_path, WALL_COLORS[color_index])
        print("\n=== A-Maze-Ing ===")
        print("1. Regenerate maze\n2. Show/Hide shortest path")
        print("3. Change maze wall color\n4. Exit")
        choice = input("Enter your choice:").strip()
        if choice == "1":
            maze.generate()
            path = solve_maze(maze)
            export_maze(maze, path, output_file)
        elif choice == "2":
            show_path = not show_path
        elif choice == "3":
            color_index = (color_index + 1) % len(WALL_COLORS)
        elif choice == "4":
            break
        else:
            print("Invalid choice.")
