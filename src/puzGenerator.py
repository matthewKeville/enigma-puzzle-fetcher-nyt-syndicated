import puz

def create_puz(puzzle_data):
    """
    Convert normalized crossword puzzle data into puz object

    Args:
        puzzle_data (dict): Output from fetcher's _parse_puzzle_file().
    Returns:
        str: puzpy.puz
    """

    """
    BEGIN VIBE CODED
    """

    width = puzzle_data["columns"]
    height = puzzle_data["rows"]
    clues = puzzle_data["clues"]

    # Initialize grid with black squares.
    grid = [
        [puz.BLACKSQUARE for _ in range(width)]
        for _ in range(height)
    ]

    # Index clues by direction and starting coordinates.
    clues_by_position = {}

    # Populate solution grid.
    for entry in clues:
        x = entry["x"]
        y = entry["y"]
        direction = entry["d"].lower()
        answer = entry["answer"].upper()

        if direction not in ("across", "down"):
            raise ValueError(f"Invalid direction: {direction}")

        key = (direction, x, y)

        if key in clues_by_position:
            raise ValueError(f"Duplicate clue position: {key}")

        clues_by_position[key] = entry

        for offset, letter in enumerate(answer):

            col = x + (offset if direction == "across" else 0)
            row = y + (offset if direction == "down" else 0)

            if not (0 <= col < width and 0 <= row < height):
                raise ValueError(
                    f"Answer extends beyond grid: {entry}"
                )

            if not letter.isalpha() or len(letter) != 1:
                raise ValueError(
                    f"Invalid grid character {letter!r}"
                )

            existing = grid[row][col]

            if existing != puz.BLACKSQUARE and existing != letter:
                raise ValueError(
                    f"Conflicting answers at ({col}, {row}): "
                    f"{existing} vs {letter}"
                )

            grid[row][col] = letter

    # Flatten grid into row-major solution string.
    solution = "".join(
        letter
        for row in grid
        for letter in row
    )

    # Initialize puzpy Puzzle.
    puzzle = puz.Puzzle()

    puzzle.width = width
    puzzle.height = height
    puzzle.solution = solution

    # Initialize empty player grid.
    puzzle.fill = "".join(
        puz.BLACKSQUARE if letter == puz.BLACKSQUARE
        else puz.BLANKSQUARE
        for letter in solution
    )

    puzzle.title = puzzle_data.get("title", "")
    puzzle.author = puzzle_data.get("author", "")

    # Calculate numbering BEFORE calling clue_numbering().
    across, down = puz.get_grid_numbering(
        puzzle.solution,
        puzzle.width,
        puzzle.height
    )

    # Allocate clue placeholders.
    puzzle.clues = [""] * (len(across) + len(down))

    # Now safely generate clue numbering.
    numbering = puzzle.clue_numbering()

    # Populate Across and Down clues.
    for direction, numbered_clues in (
        ("across", numbering.across),
        ("down", numbering.down)
    ):
        for numbered in numbered_clues:

            key = (
                direction,
                numbered["col"],
                numbered["row"]
            )

            if key not in clues_by_position:
                raise ValueError(
                    f"Missing source clue for {direction} "
                    f"at ({numbered['col']}, {numbered['row']})"
                )

            entry = clues_by_position[key]

            puzzle.clues[numbered["clue_index"]] = entry["prompt"]

    # Verify clue count.
    if len(puzzle.clues) != len(clues):
        raise ValueError(
            f"Clue count mismatch: source={len(clues)}, "
            f"generated={len(puzzle.clues)}"
        )

    """
    END VIBE CODED
    """

    return puzzle



