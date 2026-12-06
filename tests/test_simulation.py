
from types import SimpleNamespace
import pygame
import pytest
from conway import handle_keyboard, step_backward, step_forward, update_world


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


def test_single_generation_step_forward_and_backward_when_paused():
    horizontal = {(0, 0), (0, 1), (0, 2)}
    vertical = {(-1, 1), (0, 1), (1, 1)}
    alive = set(horizontal)
    stats = {"gen": 0, "peak": len(alive), "active": alive}
    history = []

    paused, *_ = handle_keyboard(
        SimpleNamespace(key=pygame.K_RIGHT),
        True,
        10,
        40,
        alive,
        stats,
        None,
        False,
        False,
        history,
    )
    assert paused is True
    assert alive == vertical
    assert stats["gen"] == 1

    paused, *_ = handle_keyboard(
        SimpleNamespace(key=pygame.K_n),
        paused,
        10,
        40,
        alive,
        stats,
        None,
        False,
        False,
        history,
    )
    assert paused is True
    assert alive == horizontal
    assert stats["gen"] == 2

    paused, *_ = handle_keyboard(
        SimpleNamespace(key=pygame.K_LEFT),
        paused,
        10,
        40,
        alive,
        stats,
        None,
        False,
        False,
        history,
    )
    assert paused is True
    assert alive == vertical
    assert stats["gen"] == 1

    paused, *_ = handle_keyboard(
        SimpleNamespace(key=pygame.K_b),
        paused,
        10,
        40,
        alive,
        stats,
        None,
        False,
        False,
        history,
    )
    assert paused is True
    assert alive == horizontal
    assert stats["gen"] == 0

    # Stepping back with empty history is a safe no-op
    assert step_backward(alive, stats, history) is False
    assert stats["gen"] == 0


def test_single_generation_step_ignored_while_running():
    alive = {(0, 0), (0, 1), (0, 2)}
    stats = {"gen": 0, "peak": 3, "active": alive}
    history = []

    paused, *_ = handle_keyboard(
        SimpleNamespace(key=pygame.K_RIGHT),
        False,
        10,
        40,
        alive,
        stats,
        None,
        False,
        False,
        history,
    )
    assert paused is False
    assert stats["gen"] == 0
    assert history == []
