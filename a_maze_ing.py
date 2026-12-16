import sys
from config_parser import read_config, parse_config


def main() -> None:
    """Execute the main program."""
    print("=== A-MAZE-ING ===")
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt")
        return
    try:
        data = read_config(sys.argv[1])
        print(parse_config(data))
    except (OSError, ValueError) as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
