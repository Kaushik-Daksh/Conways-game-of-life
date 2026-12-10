"""Pure Game of Life logic. No pygame in here, so it is easy to test."""


def update_world(alive_cells):
    """Return the next generation for a set of live (row, col) cells."""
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

    for cell, count in neighbor_counts.items():
        if cell in alive_cells:
            if count in (2, 3):
                next_alive.add(cell)
        else:
            if count == 3:
                next_alive.add(cell)

    return next_alive


def stamp_pattern(alive_cells, pattern_cells, row, col):
    """Add a pattern's cells to alive_cells, anchored at (row, col)."""
    for (dr, dc) in pattern_cells:
        alive_cells.add((row + dr, col + dc))
