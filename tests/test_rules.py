import pygame
import pytest

from simulation import (
    DEFAULT_BIRTH,
    DEFAULT_RULES,
    DEFAULT_SURVIVAL,
    format_rules,
    parse_rules,
    update_world,
)
from ui import draw_overlays, draw_rules_editor


def test_default_rules_are_conways_standard_b3_s23():
    assert DEFAULT_BIRTH == {3}
    assert DEFAULT_SURVIVAL == {2, 3}
    assert DEFAULT_RULES == "B3/S23"


def test_parse_standard_rules():
    assert parse_rules("B3/S23") == ({3}, {2, 3})


def test_parse_highlife_rules():
    assert parse_rules("B36/S23") == ({3, 6}, {2, 3})


def test_parse_is_case_insensitive_and_ignores_spaces():
    assert parse_rules(" b36 / s23 ") == ({3, 6}, {2, 3})


def test_parse_accepts_short_form_without_prefixes():
    assert parse_rules("3/23") == ({3}, {2, 3})


def test_parse_allows_empty_side():
    assert parse_rules("B/S23") == (set(), {2, 3})
    assert parse_rules("B2/S") == ({2}, set())


def test_parse_accepts_s0_for_isolated_cell_survival():
    assert parse_rules("B3/S0") == ({3}, {0})
    assert parse_rules("B3/S023") == ({3}, {0, 2, 3})


@pytest.mark.parametrize("rule", ["B0/S23", "B03/S23", "0/23", "B0/S0"])
def test_parse_rejects_b0_on_unbounded_grid(rule):
    with pytest.raises(ValueError, match="B0"):
        parse_rules(rule)


@pytest.mark.parametrize(
    "rule",
    [
        "B²/S23",
        "B٣/S23",
        "B３/S23",
        "B3/S²3",
        "B3/S٢٣",
        "B3/S２３",
    ],
)
def test_parse_rejects_non_ascii_unicode_digits(rule):
    with pytest.raises(ValueError, match="ASCII"):
        parse_rules(rule)


@pytest.mark.parametrize(
    "rule",
    [
        "",
        "   ",
        "B3S23",
        "B3/S23/S4",
        "B9/S23",
        "B3/S29",
        "B3/S2x",
        "B33/S23",
        "B3/S22",
        "B3/S23!",
        123,
    ],
)
def test_parse_rejects_invalid_rules(rule):
    with pytest.raises(ValueError):
        parse_rules(rule)


def test_format_rules_round_trips():
    birth, survival = parse_rules("B36/S023")

    assert format_rules(birth, survival) == "B36/S023"


def test_update_world_defaults_preserve_conway_behaviour():
    # Still-life block stays identical.
    block = {(0, 0), (0, 1), (1, 0), (1, 1)}
    assert update_world(block) == block

    # Horizontal blinker oscillates to vertical and back.
    horizontal = {(0, -1), (0, 0), (0, 1)}
    vertical = {(-1, 0), (0, 0), (1, 0)}
    assert update_world(horizontal) == vertical
    assert update_world(vertical) == horizontal

    # Isolated cell dies by default.
    assert update_world({(5, 5)}) == set()


def test_update_world_s0_keeps_isolated_cells_alive():
    isolated = {(0, 0), (10, 10)}

    assert update_world(isolated, birth={3}, survival={0}) == isolated
    assert update_world(isolated, birth={3}, survival={0, 2, 3}) == isolated
    assert update_world(isolated, birth={3}, survival={2, 3}) == set()


def test_update_world_s0_still_kills_cells_with_disallowed_neighbour_counts():
    # Two adjacent cells each have 1 neighbour; under S0 only, both die.
    pair = {(0, 0), (0, 1)}
    assert update_world(pair, birth={3}, survival={0}) == set()


def test_update_world_rejects_b0_directly():
    with pytest.raises(ValueError, match="B0"):
        update_world({(0, 0)}, birth={0}, survival={2, 3})


def test_update_world_uses_custom_birth_rule():
    # Six live neighbours around (0, 0): Conway does not birth it,
    # HighLife (B36) does.
    alive = {
        (-1, -1), (-1, 0), (-1, 1),
        (0, -1), (0, 1),
        (1, -1),
    }

    conway = update_world(alive, birth={3}, survival={2, 3})
    highlife = update_world(alive, birth={3, 6}, survival={2, 3})

    assert (0, 0) not in conway
    assert (0, 0) in highlife


def test_update_world_uses_custom_survival_rule():
    alive = {(0, 0), (0, 1)}

    default = update_world(alive, birth={3}, survival={2, 3})
    custom = update_world(alive, birth={3}, survival={1, 2, 3})

    assert (0, 0) not in default
    assert (0, 0) in custom


def test_update_world_seeds_rule_kills_all_live_and_births_on_two():
    # Seeds (B2/S): every live cell dies; dead cells with 2 neighbours are born.
    birth, survival = parse_rules("B2/S")
    alive = {(0, 0), (0, 1)}

    nxt = update_world(alive, birth=birth, survival=survival)

    assert (0, 0) not in nxt
    assert (0, 1) not in nxt
    assert nxt == {(-1, 0), (-1, 1), (1, 0), (1, 1)}


def test_update_world_empty_world_stays_empty_with_custom_rules():
    birth, survival = parse_rules("B3678/S034678")
    assert update_world(set(), birth=birth, survival=survival) == set()


def test_update_world_does_not_modify_input_with_custom_rules():
    alive = {(0, 0), (0, 1), (0, 2)}
    snapshot = set(alive)

    update_world(alive, birth={3, 6}, survival={2, 3})

    assert alive == snapshot


class _RecordingFont:
    """Minimal font stub for headless overlay and editor layout tests."""

    def __init__(self):
        self.rendered = []

    def size(self, text):
        return (len(text) * 8, 16)

    def get_linesize(self):
        return 18

    def render(self, text, antialias, color):
        self.rendered.append((text, color))
        return pygame.Surface(self.size(text), pygame.SRCALPHA)


def test_draw_overlays_shows_active_rule_when_stats_hidden():
    screen = pygame.Surface((800, 600))
    font = _RecordingFont()
    stats = {"gen": 1, "active": set(), "peak": 0}

    draw_overlays(
        screen,
        font,
        stats,
        paused=True,
        fps=10,
        cell_size=20,
        offset_x=0,
        offset_y=0,
        show_stats=False,
        show_lib=False,
        active_pattern=None,
        rules="B36/S23",
    )

    rendered_texts = [text for text, _ in font.rendered]
    assert "RULES: B36/S23" in rendered_texts


def test_draw_rules_editor_fits_small_window_without_overflow():
    screen = pygame.Surface((400, 300))
    font = _RecordingFont()

    draw_rules_editor(
        screen,
        font,
        "B0/S23",
        "Invalid birth rule: B0 is not supported on an unbounded grid",
    )

    rendered_texts = [text for text, _ in font.rendered]
    assert any("B0/S23_" in text for text in rendered_texts)
    assert any("unbounded" in text for text in rendered_texts)
    # Every wrapped line must fit within the 400px window with margins.
    for text, _ in font.rendered:
        assert font.size(text)[0] <= 400 - 24
