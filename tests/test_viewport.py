from viewport import screen_to_cell


def test_origin_maps_to_cell_zero_zero():
    assert screen_to_cell((0, 0), 0, 0, 40) == (0, 0)


def test_returns_row_then_column():
    # x = 85 -> column 2, y = 45 -> row 1 (cell size 40)
    assert screen_to_cell((85, 45), 0, 0, 40) == (1, 2)


def test_cell_boundaries():
    assert screen_to_cell((39, 39), 0, 0, 40) == (0, 0)
    assert screen_to_cell((40, 40), 0, 0, 40) == (1, 1)


def test_panning_offset_shifts_cells():
    # The camera has panned 100px right and 50px down.
    assert screen_to_cell((100, 50), 100, 50, 40) == (0, 0)
    assert screen_to_cell((0, 0), 100, 50, 40) == (-2, -3)


def test_zoom_changes_cell_size():
    assert screen_to_cell((95, 95), 0, 0, 10) == (9, 9)
