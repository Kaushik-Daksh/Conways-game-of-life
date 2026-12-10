from patterns import PATTERNS
from simulation import update_world


def run(cells, generations):
    for _ in range(generations):
        cells = update_world(cells)
    return cells


def cells_of(key):
    return set(PATTERNS[key]["cells"])


def test_every_pattern_has_a_name_and_cells():
    for key, pattern in PATTERNS.items():
        assert pattern["name"], key
        assert len(pattern["cells"]) > 0, key


def test_patterns_have_no_duplicate_cells():
    for key, pattern in PATTERNS.items():
        assert len(pattern["cells"]) == len(set(pattern["cells"])), key


def test_pattern_keys_are_consecutive_digits():
    # The library panel and keyboard shortcuts assume keys "1".."N".
    assert list(PATTERNS) == [str(i) for i in range(1, len(PATTERNS) + 1)]


def test_glider_pattern_travels_one_cell_diagonally_every_four_generations():
    glider = cells_of("1")

    moved = {(r + 1, c + 1) for r, c in glider}

    assert run(glider, 4) == moved


def test_pulsar_pattern_has_period_three():
    pulsar = cells_of("2")

    assert run(pulsar, 3) == pulsar
    assert run(pulsar, 1) != pulsar


def test_gosper_gun_grows_by_one_glider_every_thirty_generations():
    gun = cells_of("3")

    assert len(gun) == 36
    assert len(run(gun, 30)) == 41
    assert len(run(gun, 60)) == 46
