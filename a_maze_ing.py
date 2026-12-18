import sys
from config_parser import read_config, parse_config
from mazegen.generator import MazeGenerator
from mazegen.solver import solve_maze
from exporter import export_maze
from renderer import interactive_menu


def main() -> None:
    """Execute the main program."""
    print("=== A-MAZE-ING ===")
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt")
        return
    try:
        data = read_config(sys.argv[1])
        config = parse_config(data)
        maze = MazeGenerator(
            width=config["WIDTH"],
            height=config["HEIGHT"],
            entry=config["ENTRY"],
            exit_pos=config["EXIT"],
            perfect=config["PERFECT"],
            seed=config["SEED"]
        )
        output_file = config["OUTPUT_FILE"]
        maze.generate()
        path = solve_maze(maze)
        export_maze(maze, path, output_file)
        interactive_menu(maze, output_file)
    except (OSError, ValueError) as error:
        print(f"Error: {error}")
    except (KeyboardInterrupt, EOFError):
        print("\nExiting A-Maze-ing.")


if __name__ == "__main__":
    main()
