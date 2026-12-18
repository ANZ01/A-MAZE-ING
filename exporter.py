from mazegen.generator import MazeGenerator


def export_maze(
    maze: MazeGenerator,
    path: str,
    output_file: str
) -> None:
    """Export the maze and its shortest path to a file."""
    with open(output_file, "w", encoding="utf-8") as file:
        for row in maze.grid:
            line = "".join(format(cell, "X") for cell in row)
            file.write(line + "\n")
        file.write("\n")
        file.write(f"{maze.entry[0]},{maze.entry[1]}\n")
        file.write(f"{maze.exit_pos[0]},{maze.exit_pos[1]}\n")
        file.write(path + "\n")
