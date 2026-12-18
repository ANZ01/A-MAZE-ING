from typing import TypedDict


class MazeConfig(TypedDict):
    """Represent a validated maze configuration."""

    WIDTH: int
    HEIGHT: int
    ENTRY: tuple[int, int]
    EXIT: tuple[int, int]
    OUTPUT_FILE: str
    PERFECT: bool
    SEED: int | None


def read_config(filename: str) -> dict[str, str]:
    """Reading line by line from the file."""
    data: dict[str, str] = {}
    with open(filename, "r") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.strip()
            if line.startswith("#") or not line:
                continue
            if "=" not in line:
                raise ValueError(
                    f"Invalid syntax at line {line_number}: missing '='."
                )
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip()
            if not key:
                raise ValueError(f"Empty key at line {line_number}.")
            if key in data:
                raise ValueError(f"Duplicate key at line {line_number}: {key}")
            if not value:
                raise ValueError(f"Empty value at line {line_number}.")
            data[key] = value
    return data


def parse_config(data: dict[str, str]) -> MazeConfig:
    """Convert config values to their respective types."""
    validate_required_keys(data)
    width = int(data["WIDTH"])
    height = int(data["HEIGHT"])
    x, y = data["ENTRY"].split(",")
    entry = (int(x), int(y))
    x, y = data["EXIT"].split(",")
    exit_pos = (int(x), int(y))
    if not data["OUTPUT_FILE"]:
        raise ValueError("No output file sent.")
    if data["PERFECT"] not in ("True", "False"):
        raise ValueError("Invalid boolean value.")
    value = data.get("SEED")
    seed = int(value) if value is not None else None
    validate_dimensions(width, height, entry, exit_pos)
    return {
        "WIDTH": width,
        "HEIGHT": height,
        "ENTRY": entry,
        "EXIT": exit_pos,
        "OUTPUT_FILE": data["OUTPUT_FILE"],
        "PERFECT": data["PERFECT"] == "True",
        "SEED": seed
    }


def validate_required_keys(data: dict[str, str]) -> None:
    """Validate the presence of required configuration keys."""
    keys = ["WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT"]
    for key in keys:
        if key not in data:
            raise ValueError(f"Missing required key: {key}")


def validate_dimensions(
    width: int,
    height: int,
    entry: tuple[int, int],
    exit_pos: tuple[int, int]
) -> None:
    """Validate maze dimensions and coordinates."""
    if width <= 0 or height <= 0:
        raise ValueError("Invalid maze dimensions.")
    if entry == exit_pos:
        raise ValueError("Entry and Exit must be different.")
    entry_x, entry_y = entry
    exit_x, exit_y = exit_pos
    if not (0 <= entry_x < width and 0 <= entry_y < height):
        raise ValueError("Entry out of bounds.")
    if not (0 <= exit_x < width and 0 <= exit_y < height):
        raise ValueError("Exit out of bounds.")
