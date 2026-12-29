from types import SimpleNamespace
from unittest.mock import Mock

import pygame
import pytest

import conway


ROW = {(0, -1), (0, 0), (0, 1)}
COLUMN = {(-1, 0), (0, 0), (1, 0)}


def run_frames(monkeypatch, *batches, cells=ROW):
    """Run the actual event loop. Each batch is one frame of keys or events."""
    for name in ("init", "quit", "display", "font", "time", "mouse", "event"):
        monkeypatch.setattr(pygame, name, Mock())
    pygame.mouse.get_pos.return_value = (0, 0)
    pygame.display.set_mode.return_value.get_size.return_value = (800, 600)
    events = []
    for batch in batches:
        frame = []
        for key in batch:
            if isinstance(key, str):
                frame.extend([
                    SimpleNamespace(
                        type=pygame.KEYDOWN, key=ord(key), unicode=key
                    ),
                    SimpleNamespace(type=pygame.KEYUP, key=ord(key)),
                ])
            else:
                frame.append(key)
        events.append(frame)
    events.append([SimpleNamespace(type=pygame.QUIT)])
    pygame.event.get.side_effect = events
    frames = []

    def record(screen, font, stats, paused, *args):
        if not frames:
            stats["active"].update(cells)
        live = stats["active"].copy()
        frames.append((stats["gen"], stats["peak"], paused, live))

    monkeypatch.setattr(conway, "draw_grid", Mock())
    monkeypatch.setattr(conway, "draw_overlays", record)
    monkeypatch.setattr(conway, "draw_rules_editor", Mock())
    with pytest.raises(SystemExit):
        conway.main()
    return frames[1:]


def test_paused_steps_restore_grid_counter_and_peak(monkeypatch):
    frames = run_frames(monkeypatch, "p", "n", "", "nn", "pp", "p", "p")
    start = (0, 0, True, ROW)
    first = (1, 3, True, COLUMN)
    assert frames == [
        start, first, first, (3, 3, True, COLUMN), first, start, start,
    ]


def test_running_ignores_steps_and_saves_last_generation(monkeypatch):
    frames = run_frames(monkeypatch, " ", "np", " ", "p")
    assert frames == [
        (1, 3, False, COLUMN),
        (2, 3, False, ROW),
        (2, 3, True, ROW),
        (1, 3, True, COLUMN),
    ]


def test_retreat_from_extinction_and_clear(monkeypatch):
    single = {(0, 0)}
    frames = run_frames(monkeypatch, "n", "p", "ncp", "p", cells=single)
    assert frames == [
        (1, 0, True, set()),
        (0, 0, True, single),
        (0, 0, True, set()),
        (0, 0, True, set()),
    ]


def test_held_keys_step_only_once_until_release(monkeypatch):
    n = SimpleNamespace(type=pygame.KEYDOWN, key=pygame.K_n)
    p = SimpleNamespace(type=pygame.KEYDOWN, key=pygame.K_p)
    up = SimpleNamespace(type=pygame.KEYUP, key=pygame.K_n)
    frames = run_frames(monkeypatch, [n, n], [n], [up, n], [p, p], [p])
    assert [s[0] for s in frames] == [1, 1, 2, 1, 1]


def test_history_stops_at_oldest_retained_board(monkeypatch):
    steps = conway.HISTORY_LIMIT + 2
    frames = run_frames(monkeypatch, "n" * steps, "p" * steps)
    assert frames[-1] == (2, 3, True, ROW)


def test_oversized_board_breaks_history(monkeypatch):
    monkeypatch.setattr(conway, "HISTORY_CELL_LIMIT", 3)
    triangle = {(0, 0), (0, 1), (1, 0)}
    frames = run_frames(monkeypatch, "nnpp", cells=triangle)
    assert frames[-1] == (2, 4, True, triangle | {(1, 1)})


@pytest.mark.parametrize("events", [
    [SimpleNamespace(type=pygame.VIDEORESIZE, w=640, h=480)],
    [SimpleNamespace(type=pygame.KEYDOWN, key=pygame.K_F11)],
    [SimpleNamespace(type=pygame.MOUSEBUTTONDOWN, button=1)],
    ["l", "1", SimpleNamespace(type=pygame.MOUSEBUTTONDOWN, button=1)],
])
def test_resize_or_edit_discards_history(monkeypatch, events):
    frames = run_frames(monkeypatch, "n", events, "p")
    assert frames[2] == frames[1]
    assert frames[2][0] == 1


def test_panels_zoom_speed_and_pattern_selection_keep_history(monkeypatch):
    frames = run_frames(monkeypatch, "n", "sl1=]", "p")
    assert frames[1] == (1, 3, True, COLUMN)
    assert frames[2] == (0, 0, True, ROW)


def test_rule_editor_and_custom_rules(monkeypatch):
    change = "\b" * 6 + "b/s0\r"
    frames = run_frames(monkeypatch, "n", "rn", "p", change, "p", "n", "p")
    assert frames[:5] == [(1, 3, True, COLUMN)] * 5
    assert frames[5] == (2, 3, True, set())
    assert frames[6] == frames[0]
