"""Pure Game of Life logic. No pygame in here, so it is easy to test."""

# Conway's Game of Life: birth on exactly 3 neighbours, survive on 2 or 3.
DEFAULT_BIRTH = frozenset({3})
DEFAULT_SURVIVAL = frozenset({2, 3})
DEFAULT_RULES = "B3/S23"

MAX_NEIGHBOURS = 8
ASCII_DIGITS = frozenset("0123456789")


def _parse_counts(text, label, *, min_count=0):
    """Turn a string like "23" into a frozenset of neighbour counts."""
    counts = set()

    for char in text:
        if char not in ASCII_DIGITS:
            raise ValueError(
                f"Invalid {label} rule: {text!r} must contain ASCII digits "
                f"{min_count}-{MAX_NEIGHBOURS} only"
            )

        count = int(char)

        if count < min_count or count > MAX_NEIGHBOURS:
            if label == "birth" and count == 0:
                raise ValueError(
                    "Invalid birth rule: B0 is not supported on an unbounded grid"
                )
            raise ValueError(
                f"Invalid {label} rule: {count} is not between "
                f"{min_count} and {MAX_NEIGHBOURS}"
            )

        if count in counts:
            raise ValueError(
                f"Invalid {label} rule: duplicate neighbour count {count}"
            )

        counts.add(count)

    return frozenset(counts)


def parse_rules(rule_string):
    """Parse a rule such as "B3/S23" into (birth, survival) sets.

    Both "B3/S23" and the shorter "3/23" form are accepted. An empty
    side (for example "B/S23") is valid and means "no counts".
    Survival count 0 (S0) is supported for isolated live cells; birth
    count 0 (B0) is rejected because the grid is unbounded.
    Raises ValueError for malformed or unsupported rules.
    """
    if not isinstance(rule_string, str):
        raise ValueError("Rules must be given as a string like B3/S23")

    text = rule_string.strip().upper().replace(" ", "")

    if not text:
        raise ValueError("Rules cannot be empty")

    if text.count("/") != 1:
        raise ValueError("Rules must look like B3/S23")

    birth_text, survival_text = text.split("/")

    if birth_text.startswith("B"):
        birth_text = birth_text[1:]

    if survival_text.startswith("S"):
        survival_text = survival_text[1:]

    birth = _parse_counts(birth_text, "birth", min_count=1)
    survival = _parse_counts(survival_text, "survival", min_count=0)

    return birth, survival


def format_rules(birth, survival):
    """Render birth/survival sets as a canonical rule string like B3/S23."""
    birth_text = "".join(str(n) for n in sorted(birth))
    survival_text = "".join(str(n) for n in sorted(survival))

    return f"B{birth_text}/S{survival_text}"


def update_world(alive_cells, birth=DEFAULT_BIRTH, survival=DEFAULT_SURVIVAL):
    """Return the next generation for a set of live (row, col) cells.

    ``birth`` and ``survival`` are collections of neighbour counts. They
    default to Conway's standard B3/S23 rules, so existing callers keep
    working unchanged. ``0 in birth`` (B0) is rejected on this unbounded
    sparse grid; ``0 in survival`` (S0) keeps isolated live cells alive.
    """
    if 0 in birth:
        raise ValueError(
            "Birth count 0 (B0) is not supported on an unbounded grid"
        )

    next_alive = set()
    neighbor_counts = {}

    for (r, c) in alive_cells:
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue

                neighbor = (r + dr, c + dc)
                neighbor_counts[neighbor] = (
                    neighbor_counts.get(neighbor, 0) + 1
                )

    for cell in alive_cells:
        if neighbor_counts.get(cell, 0) in survival:
            next_alive.add(cell)

    for cell, count in neighbor_counts.items():
        if cell not in alive_cells and count in birth:
            next_alive.add(cell)

    return next_alive


def stamp_pattern(alive_cells, pattern_cells, row, col):
    """Add a pattern's cells to alive_cells, anchored at (row, col)."""
    for (dr, dc) in pattern_cells:
        alive_cells.add((row + dr, col + dc))
