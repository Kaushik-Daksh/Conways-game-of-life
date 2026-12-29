import json
from types import SimpleNamespace
from unittest.mock import Mock

import pygame
import pytest

import conway
from simulation import DEFAULT_BIRTH, DEFAULT_SURVIVAL, parse_rules
from state_io import (
    STATE_FORMAT,
    STATE_VERSION,
    StateIOError,
    deserialize_state,
    export_state,
    import_state,
    serialize_state,
)


def test_export_and_import_round_trip(tmp_path):
    cells = {(-3, 5), (0, 0), (2, -1)}
    state_file = tmp_path / "saved" / "game.json"

    export_state(state_file, cells, generation=17, peak=42, rules="B36/S23")
    assert state_file.exists()

    raw = json.loads(state_file.read_text(encoding="utf-8"))
    assert raw == {
        "format": STATE_FORMAT,
        "version": STATE_VERSION,
        "generation": 17,
        "peak": 42,
        "rules": "B36/S23",
        "cells": [[-3, 5], [0, 0], [2, -1]],
    }

    loaded = import_state(state_file)
    assert loaded["alive_cells"] == cells
    assert loaded["generation"] == 17
    assert loaded["peak"] == 42
    assert (loaded["birth"], loaded["survival"]) == parse_rules("B36/S23")
    assert loaded["rules"] == "B36/S23"


def test_import_empty_board_and_default_optional_fields(tmp_path):
    state_file = tmp_path / "minimal.json"
    state_file.write_text(
        json.dumps(
            {
                "format": STATE_FORMAT,
                "version": STATE_VERSION,
                "generation": 0,
                "cells": [],
            }
        ),
        encoding="utf-8",
    )

    loaded = import_state(state_file)
    assert loaded["alive_cells"] == set()
    assert loaded["generation"] == 0
    assert loaded["peak"] == 0
    assert (loaded["birth"], loaded["survival"]) == (DEFAULT_BIRTH, DEFAULT_SURVIVAL)


def test_import_raises_for_missing_or_corrupt_files(tmp_path):
    with pytest.raises(StateIOError, match="Could not read"):
        import_state(tmp_path / "does_not_exist.json")

    bad_json = tmp_path / "corrupt.json"
    bad_json.write_text("{not valid json", encoding="utf-8")
    with pytest.raises(StateIOError, match="not valid JSON"):
        import_state(bad_json)


@pytest.mark.parametrize(
    "payload",
    [
        [],
        {"format": "other-tool", "version": 1, "generation": 0, "cells": []},
        {"format": STATE_FORMAT, "version": 99, "generation": 0, "cells": []},
        {"format": STATE_FORMAT, "version": True, "generation": 0, "cells": []},
        {"format": STATE_FORMAT, "version": 1, "cells": []},
        {"format": STATE_FORMAT, "version": 1, "generation": -1, "cells": []},
        {"format": STATE_FORMAT, "version": 1, "generation": True, "cells": []},
        {"format": STATE_FORMAT, "version": 1, "generation": 0, "cells": "bad"},
        {"format": STATE_FORMAT, "version": 1, "generation": 0, "cells": [[1]]},
        {"format": STATE_FORMAT, "version": 1, "generation": 0, "cells": [[1, "2"]]},
        {"format": STATE_FORMAT, "version": 1, "generation": 0, "cells": [[True, 0]]},
        {"format": STATE_FORMAT, "version": 1, "generation": 0, "cells": [], "peak": -5},
        {
            "format": STATE_FORMAT,
            "version": 1,
            "generation": 0,
            "cells": [],
            "rules": "B0/S23",
        },
    ],
)
def test_deserialize_rejects_invalid_or_incompatible_payloads(payload):
    with pytest.raises(StateIOError):
        deserialize_state(payload)


def test_serialize_rejects_invalid_inputs():
    with pytest.raises(StateIOError):
        serialize_state(set(), -1)
    with pytest.raises(StateIOError):
        serialize_state({("a", 0)}, 0)


def _key_events(text):
    events = []
    for ch in text:
        if ch == "\r":
            key = pygame.K_RETURN
            uni = "\r"
        elif ch == "\b":
            key = pygame.K_BACKSPACE
            uni = ""
        elif ch == "\x1b":
            key = pygame.K_ESCAPE
            uni = ""
        else:
            key = ord(ch.lower()) if ch.isalpha() else ord(ch)
            uni = ch
        events.append(SimpleNamespace(type=pygame.KEYDOWN, key=key, unicode=uni))
        events.append(SimpleNamespace(type=pygame.KEYUP, key=key))
    return events


def test_event_loop_export_and_import_restores_cells_and_generation(
    monkeypatch, tmp_path
):
    state_file = tmp_path / "loop_state.json"
    monkeypatch.setattr(conway, "DEFAULT_STATE_PATH", state_file)

    for name in ("init", "quit", "display", "font", "time", "mouse", "event"):
        monkeypatch.setattr(pygame, name, Mock())
    pygame.mouse.get_pos.return_value = (0, 0)
    pygame.display.set_mode.return_value.get_size.return_value = (800, 600)

    blinker = {(0, -1), (0, 0), (0, 1)}
    events = [
        _key_events("n"),        # advance to gen 1 (vertical blinker)
        _key_events("e\r"),      # export to state_file
        _key_events("c"),        # clear board (gen 0, empty)
        _key_events("i\r"),      # import from state_file (restores gen 1 + cells)
        [SimpleNamespace(type=pygame.QUIT)],
    ]
    pygame.event.get.side_effect = events
    frames = []

    def record(screen, font, stats, paused, *args):
        if not frames:
            stats["active"].update(blinker)
        frames.append((stats["gen"], stats["peak"], paused, stats["active"].copy()))

    monkeypatch.setattr(conway, "draw_grid", Mock())
    monkeypatch.setattr(conway, "draw_overlays", record)
    monkeypatch.setattr(conway, "draw_rules_editor", Mock())
    monkeypatch.setattr(conway, "draw_state_dialog", Mock())

    with pytest.raises(SystemExit):
        conway.main()

    assert state_file.exists()
    # Frame 1: after 'n' -> gen 1, vertical blinker
    vertical = {(-1, 0), (0, 0), (1, 0)}
    assert frames[1] == (1, 3, True, vertical)
    # Frame 3: after 'c' -> cleared
    assert frames[3] == (0, 0, True, set())
    # Frame 4: after 'i\r' -> restored gen 1 and vertical blinker
    assert frames[4] == (1, 3, True, vertical)


def test_event_loop_invalid_import_does_not_crash_or_alter_board(
    monkeypatch, tmp_path
):
    bad_file = tmp_path / "broken.json"
    bad_file.write_text("not-json", encoding="utf-8")
    monkeypatch.setattr(conway, "DEFAULT_STATE_PATH", bad_file)

    for name in ("init", "quit", "display", "font", "time", "mouse", "event"):
        monkeypatch.setattr(pygame, name, Mock())
    pygame.mouse.get_pos.return_value = (0, 0)
    pygame.display.set_mode.return_value.get_size.return_value = (800, 600)

    initial = {(1, 1), (1, 2)}
    events = [
        _key_events("i\r"),      # attempt to import corrupt file -> error shown
        _key_events("\x1b"),     # Esc closes dialog cleanly
        [SimpleNamespace(type=pygame.QUIT)],
    ]
    pygame.event.get.side_effect = events
    frames = []
    dialog_errors = []

    def record(screen, font, stats, paused, *args):
        if not frames:
            stats["active"].update(initial)
        frames.append((stats["gen"], stats["active"].copy()))

    def record_dialog(screen, font, mode, path_input, state_error):
        if state_error:
            dialog_errors.append(state_error)

    monkeypatch.setattr(conway, "draw_grid", Mock())
    monkeypatch.setattr(conway, "draw_overlays", record)
    monkeypatch.setattr(conway, "draw_rules_editor", Mock())
    monkeypatch.setattr(conway, "draw_state_dialog", record_dialog)

    with pytest.raises(SystemExit):
        conway.main()

    assert frames[-1] == (0, initial)
    assert any("not valid JSON" in err for err in dialog_errors)
