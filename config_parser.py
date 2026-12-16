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


def parse_config(
    data: dict[str, str]
) -> dict[str, int | str | bool | tuple[int, int] | None]:
    """Convert config values to their respective types."""
    parsed: dict[str, int | str | bool | tuple[int, int] | None] = {}
    validate_required_keys(data)
    width = int(data["WIDTH"])
    parsed["WIDTH"] = width
    height = int(data["HEIGHT"])
    parsed["HEIGHT"] = height
    x, y = data["ENTRY"].split(",")
    entry = (int(x), int(y))
    parsed["ENTRY"] = entry
    x, y = data["EXIT"].split(",")
    exit_pos = (int(x), int(y))
    parsed["EXIT"] = exit_pos
    if not data["OUTPUT_FILE"]:
        raise ValueError("No output file sent.")
    parsed["OUTPUT_FILE"] = data["OUTPUT_FILE"]
    if data["PERFECT"] not in ("True", "False"):
        raise ValueError("Invalid boolean value")
    parsed["PERFECT"] = data["PERFECT"] == "True"
    value = data.get("SEED")
    if value is None:
        parsed["SEED"] = value
    else:
        parsed["SEED"] = int(value)
    validate_dimensions(width, height, entry, exit_pos)
    return parsed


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


if __name__ == "__main__":
    data = read_config("config.txt")
    print(parse_config(data))
