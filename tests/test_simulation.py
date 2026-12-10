
import pytest
from simulation import stamp_pattern, update_world


def test_empty_world():
    assert update_world(set()) == set()


def test_isolated_cell_dies():
    alive = {(0, 0)}

    assert update_world(alive) == set()


def test_underpopulation():
    alive = {(0, 0), (0, 1)}

    assert update_world(alive) == set()


def test_still_life_block():
    alive = {
        (0, 0), (0, 1),
        (1, 0), (1, 1)
    }

    assert update_world(alive) == alive


def test_blinker_oscillator():
    horizontal = {
        (0, 0), (0, 1), (0, 2)
    }

    vertical = {
        (-1, 1), (0, 1), (1, 1)
    }

    assert update_world(horizontal) == vertical
    assert update_world(vertical) == horizontal


def test_overpopulation():
    alive = {
        (0, 0), (0, 1),
        (0, 2), (1, 1),
        (1, 0)
    }

    result = update_world(alive)

    assert (0, 1) not in result

def test_reproduction():
    alive = {
        (0, 0), (0, 1), (1, 0)
    }

    result = update_world(alive)

    assert (1, 1) in result


def test_survival_with_two_neighbours():
    alive = {
        (0, 0), (0, 1), (1, 0)
    }

    result = update_world(alive)

    assert (0, 0) in result



def test_survival_with_three_neighbours():
    alive = {
        (0, 0), (0, 1),
        (1, 0), (1, 1)
    }

    result = update_world(alive)

    assert (1, 1) in result


def test_glider_moves_diagonally():
    glider = {
        (0, 1),
        (1, 2),
        (2, 0), (2, 1), (2, 2)
    }

    expected = {
        (1, 2),
        (2, 3),
        (3, 1), (3, 2), (3, 3)
    }

    result = glider

    for _ in range(4):
        result = update_world(result)

    assert result == expected


def test_update_world_does_not_modify_input():
    alive = {(0, 0), (0, 1), (0, 2)}
    snapshot = set(alive)

    update_world(alive)

    assert alive == snapshot


def test_stamp_pattern_offsets_cells():
    alive = set()

    stamp_pattern(alive, [(0, 0), (1, 2)], 10, 20)

    assert alive == {(10, 20), (11, 22)}


def test_stamp_pattern_keeps_existing_cells():
    alive = {(0, 0)}

    stamp_pattern(alive, [(1, 1)], 0, 0)

    assert alive == {(0, 0), (1, 1)}
