import pytest

from simulation import (
    DEFAULT_BIRTH,
    DEFAULT_RULES,
    DEFAULT_SURVIVAL,
    format_rules,
    parse_rules,
    update_world,
)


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


@pytest.mark.parametrize(
    "rule",
    [
        "",
        "B3S23",
        "B3/S23/S4",
        "B9/S23",
        "B3/S2x",
        "B33/S23",
        "B3/S23!",
    ],
)
def test_parse_rejects_invalid_rules(rule):
    with pytest.raises(ValueError):
        parse_rules(rule)


def test_format_rules_round_trips():
    birth, survival = parse_rules("B36/S23")

    assert format_rules(birth, survival) == "B36/S23"


def test_update_world_still_defaults_to_conway():
    # A dead cell with exactly three neighbours is born.
    alive = {(0, 0), (0, 1), (1, 0)}

    assert (1, 1) in update_world(alive)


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
    # A live cell with one neighbour dies by default but can be kept
    # alive with a survival rule that includes 1.
    alive = {(0, 0), (0, 1)}

    default = update_world(alive, birth={3}, survival={2, 3})
    custom = update_world(alive, birth={3}, survival={1, 2, 3})

    assert (0, 0) not in default
    assert (0, 0) in custom


def test_update_world_does_not_modify_input_with_custom_rules():
    alive = {(0, 0), (0, 1), (0, 2)}
    snapshot = set(alive)

    update_world(alive, birth={3, 6}, survival={2, 3})

    assert alive == snapshot
