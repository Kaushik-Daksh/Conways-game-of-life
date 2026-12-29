"""Conway's Game of Life - entry point and main event loop.

Run with:  python conway.py
"""

import sys
from collections import deque

import pygame

from config import MIN_HEIGHT, MIN_WIDTH, WINDOWED_HEIGHT, WINDOWED_WIDTH
from patterns import PATTERNS
from simulation import (
    DEFAULT_BIRTH,
    DEFAULT_SURVIVAL,
    format_rules,
    parse_rules,
    stamp_pattern,
    update_world,
)
from state_io import DEFAULT_STATE_PATH, StateIOError, export_state, import_state
from ui import (
    draw_grid,
    draw_overlays,
    draw_rules_editor,
    draw_state_dialog,
    handle_keyboard,
)
from viewport import screen_to_cell

HISTORY_LIMIT = 16
HISTORY_CELL_LIMIT = 4096


def main():
    pygame.init()

    # Start as a normal RESIZABLE Windows window
    screen = pygame.display.set_mode(
        (WINDOWED_WIDTH, WINDOWED_HEIGHT),
        pygame.RESIZABLE
    )

    pygame.display.set_caption(
        "Conway's Game of Life"
    )

    font = pygame.font.SysFont(
        "Courier New",
        14,
        bold=True
    )

    clock = pygame.time.Clock()

    alive_cells = set()
    history = deque(maxlen=HISTORY_LIMIT)
    held_steps = set()

    stats = {
        'gen': 0,
        'peak': 0,
        'active': alive_cells
    }

    paused = True

    cell_size = 40
    fps = 10

    offset_x, offset_y = 0, 0

    drawing_mode = None
    panning = False

    active_pattern = None

    show_stats = False
    show_lib = False

    # Custom rule state. Defaults to Conway's standard B3/S23.
    birth = DEFAULT_BIRTH
    survival = DEFAULT_SURVIVAL

    # None when the rule editor is closed; otherwise the text being typed.
    rules_input = None
    rule_error = None

    # State export/import dialog ("export", "import", or None when closed).
    state_dialog_mode = None
    state_path_input = str(DEFAULT_STATE_PATH)
    state_error = None
    status_message = None
    status_frames = 0

    last_mouse_pos = (0, 0)

    # Current window size (kept in sync with the screen)
    width, height = WINDOWED_WIDTH, WINDOWED_HEIGHT

    # Fullscreen state
    fullscreen = False

    # Remember the last windowed size
    windowed_width = WINDOWED_WIDTH
    windowed_height = WINDOWED_HEIGHT

    def advance_generation():
        nonlocal alive_cells

        # A tuple avoids retaining the backing table of a sparse set.
        if len(alive_cells) <= HISTORY_CELL_LIMIT:
            history.append((tuple(alive_cells), stats["gen"], stats["peak"]))
        else:
            history.clear()  # Never retreat across a missing generation.

        alive_cells = update_world(
            alive_cells,
            birth=birth,
            survival=survival
        )

        stats['active'] = alive_cells
        stats['gen'] += 1

        if len(alive_cells) > stats['peak']:
            stats['peak'] = len(alive_cells)

    def retreat_generation():
        nonlocal alive_cells
        cells, stats["gen"], stats["peak"] = history.pop()
        alive_cells = set(cells)
        stats["active"] = alive_cells

    while True:

        mouse_pos = pygame.mouse.get_pos()

        # Draw everything
        draw_grid(
            screen,
            alive_cells,
            cell_size,
            offset_x,
            offset_y,
            active_pattern,
            mouse_pos
        )

        draw_overlays(
            screen,
            font,
            stats,
            paused,
            fps,
            cell_size,
            offset_x,
            offset_y,
            show_stats,
            show_lib,
            active_pattern,
            format_rules(birth, survival),
            bool(history),
            status_message if status_frames > 0 else None,
        )

        if status_frames > 0:
            status_frames -= 1

        if rules_input is not None:
            draw_rules_editor(
                screen,
                font,
                rules_input,
                rule_error
            )
        elif state_dialog_mode is not None:
            draw_state_dialog(
                screen,
                font,
                state_dialog_mode,
                state_path_input,
                state_error,
            )

        for event in pygame.event.get():

            # Quit
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # Window resized / maximized
            elif event.type == pygame.VIDEORESIZE:

                if not fullscreen:
                    history.clear()
                    width = max(MIN_WIDTH, event.w)
                    height = max(MIN_HEIGHT, event.h)

                    windowed_width = width
                    windowed_height = height

                    screen = pygame.display.set_mode(
                        (width, height),
                        pygame.RESIZABLE
                    )

            elif event.type == pygame.KEYUP:
                held_steps.discard(event.key)

            elif event.type == pygame.WINDOWFOCUSLOST:
                held_steps.clear()

            # Keyboard
            elif event.type == pygame.KEYDOWN:

                if (
                    event.key in (pygame.K_n, pygame.K_p)
                    and rules_input is None
                    and state_dialog_mode is None
                ):
                    repeated = getattr(event, "repeat", False)
                    if repeated or event.key in held_steps:
                        continue
                    held_steps.add(event.key)
                    if not paused:
                        continue

                    if event.key == pygame.K_n:
                        advance_generation()
                    elif history:
                        retreat_generation()
                    else:
                        continue
                    drawing_mode = None
                    continue

                # Editing export/import file path
                if state_dialog_mode is not None:

                    if event.key == pygame.K_ESCAPE:
                        state_dialog_mode = None
                        state_error = None

                    elif event.key in (
                        pygame.K_RETURN,
                        pygame.K_KP_ENTER
                    ):
                        path_text = state_path_input.strip()
                        if state_dialog_mode == "export":
                            try:
                                saved = export_state(
                                    path_text,
                                    alive_cells,
                                    stats["gen"],
                                    peak=stats["peak"],
                                    rules=format_rules(birth, survival),
                                )
                            except StateIOError as exc:
                                state_error = str(exc)
                            else:
                                state_dialog_mode = None
                                state_error = None
                                status_message = f"Exported state to {saved}"
                                status_frames = 180
                        else:
                            try:
                                loaded = import_state(path_text)
                            except StateIOError as exc:
                                state_error = str(exc)
                            else:
                                alive_cells = loaded["alive_cells"]
                                stats["active"] = alive_cells
                                stats["gen"] = loaded["generation"]
                                stats["peak"] = loaded["peak"]
                                birth = loaded["birth"]
                                survival = loaded["survival"]
                                history.clear()
                                drawing_mode = None
                                paused = True
                                state_dialog_mode = None
                                state_error = None
                                status_message = (
                                    f"Imported state (Gen {stats['gen']}, "
                                    f"{len(alive_cells)} cells)"
                                )
                                status_frames = 180

                    elif event.key == pygame.K_BACKSPACE:
                        state_path_input = state_path_input[:-1]
                        state_error = None

                    elif event.unicode and event.unicode.isprintable():
                        state_path_input += event.unicode
                        state_error = None

                    continue

                # Editing custom rules
                if rules_input is not None:

                    if event.key == pygame.K_ESCAPE:
                        rules_input = None
                        rule_error = None

                    elif event.key in (
                        pygame.K_RETURN,
                        pygame.K_KP_ENTER
                    ):
                        old_rules = birth, survival
                        if rules_input.strip():
                            try:
                                birth, survival = parse_rules(
                                    rules_input
                                )
                            except ValueError as exc:
                                rule_error = str(exc)
                            else:
                                rules_input = None
                                rule_error = None
                        else:
                            # Empty input = reset to standard rules.
                            birth = DEFAULT_BIRTH
                            survival = DEFAULT_SURVIVAL
                            rules_input = None
                            rule_error = None

                        if (birth, survival) != old_rules:
                            history.clear()

                    elif event.key == pygame.K_BACKSPACE:
                        rules_input = rules_input[:-1]
                        rule_error = None

                    elif event.unicode and event.unicode in (
                        "bBsS0123456789/"
                    ):
                        rules_input += event.unicode
                        rule_error = None

                # F11 = toggle true fullscreen
                elif event.key == pygame.K_F11:

                    history.clear()
                    if not fullscreen:

                        # Remember current window size
                        windowed_width = width
                        windowed_height = height

                        # Enter true fullscreen
                        screen = pygame.display.set_mode(
                            (0, 0),
                            pygame.FULLSCREEN
                        )

                        width, height = screen.get_size()

                        fullscreen = True

                    else:

                        # Return to previous window size
                        width = windowed_width
                        height = windowed_height

                        screen = pygame.display.set_mode(
                            (width, height),
                            pygame.RESIZABLE
                        )

                        fullscreen = False

                # R = open the custom rule editor
                elif event.key == pygame.K_r:
                    rules_input = format_rules(birth, survival)
                    rule_error = None

                # E = export current simulation state to a JSON file
                elif event.key == pygame.K_e:
                    state_dialog_mode = "export"
                    state_error = None
                    drawing_mode = None

                # I = import a saved simulation state from a JSON file
                elif event.key == pygame.K_i:
                    state_dialog_mode = "import"
                    state_error = None
                    drawing_mode = None

                else:

                    if event.key == pygame.K_c:
                        history.clear()
                        drawing_mode = None

                    (
                        paused,
                        fps,
                        cell_size,
                        active_pattern,
                        show_stats,
                        show_lib
                    ) = handle_keyboard(
                        event,
                        paused,
                        fps,
                        cell_size,
                        alive_cells,
                        stats,
                        active_pattern,
                        show_stats,
                        show_lib
                    )

            # Mouse button pressed
            elif event.type == pygame.MOUSEBUTTONDOWN:

                # Left click = draw / erase
                if event.button == 1:

                    history.clear()
                    r, c = screen_to_cell(
                        mouse_pos, offset_x, offset_y, cell_size
                    )

                    if active_pattern:

                        stamp_pattern(
                            alive_cells,
                            PATTERNS[active_pattern]["cells"],
                            r,
                            c
                        )

                    else:

                        if (r, c) in alive_cells:

                            alive_cells.remove(
                                (r, c)
                            )

                            drawing_mode = 0

                        else:

                            alive_cells.add(
                                (r, c)
                            )

                            drawing_mode = 1

                # Middle OR right click = pan
                elif event.button in (2, 3):

                    panning = True
                    last_mouse_pos = mouse_pos

            # Mouse button released
            elif event.type == pygame.MOUSEBUTTONUP:

                if event.button == 1:
                    drawing_mode = None

                elif event.button in (2, 3):
                    panning = False

        # Panning
        if panning:

            mouse_pos = pygame.mouse.get_pos()

            dx = (
                mouse_pos[0]
                - last_mouse_pos[0]
            )

            dy = (
                mouse_pos[1]
                - last_mouse_pos[1]
            )

            offset_x += dx
            offset_y += dy

            last_mouse_pos = mouse_pos

        # Drawing
        elif drawing_mode is not None and not active_pattern:

            mouse_pos = pygame.mouse.get_pos()

            r, c = screen_to_cell(
                mouse_pos, offset_x, offset_y, cell_size
            )

            if drawing_mode == 1 and (r, c) not in alive_cells:
                history.clear()
                alive_cells.add((r, c))

            elif drawing_mode == 0:

                if (r, c) in alive_cells:
                    history.clear()
                    alive_cells.remove((r, c))

        # Run simulation
        if not paused:
            advance_generation()

        pygame.display.flip()

        clock.tick(
            fps if not paused else 60
        )


if __name__ == "__main__":
    main()
