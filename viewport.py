"""Screen <-> grid coordinate maths (no pygame, so it can be tested)."""


def screen_to_cell(pos, offset_x, offset_y, cell_size):
    """Convert a screen position (x, y) to a grid cell (row, col)."""
    col = int((pos[0] - offset_x) // cell_size)
    row = int((pos[1] - offset_y) // cell_size)
    return row, col
