from types import SimpleNamespace

import pygame

from patterns import PATTERNS
from ui import handle_keyboard


def press(key, **overrides):
    """Call handle_keyboard with a fake key event and sensible defaults.

    Returns a dict of the resulting state, plus the alive_cells and stats
    objects (handle_keyboard changes those in place).
    """
    state = dict(
        paused=False,
        fps=10,
        cell_size=40,
        alive_cells={(0, 0), (1, 1)},
        stats={"gen": 7, "peak": 12, "active": None},
        active_pattern=None,
        show_stats=False,
        show_lib=False,
    )
    state.update(overrides)

    paused, fps, cell_size, active_pattern, show_stats, show_lib = (
        handle_keyboard(SimpleNamespace(key=key), **state)
    )

    return dict(
        paused=paused,
        fps=fps,
        cell_size=cell_size,
        active_pattern=active_pattern,
        show_stats=show_stats,
        show_lib=show_lib,
        alive_cells=state["alive_cells"],
        stats=state["stats"],
    )


# --- Pause / resume ---------------------------------------------------

def test_space_pauses_a_running_simulation():
    assert press(pygame.K_SPACE, paused=False)["paused"] is True


def test_space_resumes_a_paused_simulation():
    assert press(pygame.K_SPACE, paused=True)["paused"] is False


# --- Clear board ------------------------------------------------------

def test_c_clears_all_live_cells():
    assert press(pygame.K_c)["alive_cells"] == set()


def test_c_resets_generation_and_peak_counters():
    result = press(pygame.K_c)

    assert result["stats"]["gen"] == 0
    assert result["stats"]["peak"] == 0


def test_c_pauses_the_simulation():
    assert press(pygame.K_c, paused=False)["paused"] is True


# --- Speed and zoom ---------------------------------------------------

def test_right_bracket_speeds_up():
    assert press(pygame.K_RIGHTBRACKET, fps=10)["fps"] == 12


def test_left_bracket_slows_down():
    assert press(pygame.K_LEFTBRACKET, fps=10)["fps"] == 8


def test_speed_is_limited_to_between_1_and_60():
    assert press(pygame.K_RIGHTBRACKET, fps=60)["fps"] == 60
    assert press(pygame.K_LEFTBRACKET, fps=1)["fps"] == 1


def test_zoom_in_and_out():
    assert press(pygame.K_EQUALS, cell_size=40)["cell_size"] == 44
    assert press(pygame.K_MINUS, cell_size=40)["cell_size"] == 36


def test_zoom_is_limited_to_between_4_and_120():
    assert press(pygame.K_EQUALS, cell_size=120)["cell_size"] == 120
    assert press(pygame.K_MINUS, cell_size=4)["cell_size"] == 4


# --- Panels and patterns ----------------------------------------------

def test_s_toggles_the_stats_panel():
    assert press(pygame.K_s, show_stats=False)["show_stats"] is True
    assert press(pygame.K_s, show_stats=True)["show_stats"] is False


def test_l_toggles_the_pattern_library():
    assert press(pygame.K_l, show_lib=False)["show_lib"] is True
    assert press(pygame.K_l, show_lib=True)["show_lib"] is False


def test_number_keys_select_a_pattern_when_the_library_is_open():
    assert press(pygame.K_1, show_lib=True)["active_pattern"] == "1"
    assert press(pygame.K_2, show_lib=True)["active_pattern"] == "2"
    assert press(pygame.K_3, show_lib=True)["active_pattern"] == "3"


def test_number_keys_do_nothing_when_the_library_is_closed():
    assert press(pygame.K_1, show_lib=False)["active_pattern"] is None


def test_selectable_pattern_keys_exist_in_the_pattern_registry():
    for key in ("1", "2", "3"):
        assert key in PATTERNS


def test_escape_clears_the_stamp_and_closes_both_panels():
    result = press(
        pygame.K_ESCAPE,
        active_pattern="2",
        show_stats=True,
        show_lib=True,
    )

    assert result["active_pattern"] is None
    assert result["show_stats"] is False
    assert result["show_lib"] is False


def test_escape_does_not_touch_the_board_or_pause_state():
    result = press(pygame.K_ESCAPE, paused=False)

    assert result["alive_cells"] == {(0, 0), (1, 1)}
    assert result["paused"] is False
