import pygame
import sys

# --- Configuration & Styling ---
WIDTH, HEIGHT = 800, 600
WINDOWED_WIDTH, WINDOWED_HEIGHT = 800, 600

COLOR_BG = (10, 10, 15)
COLOR_GRID = (22, 22, 30)
COLOR_ALIVE = (0, 255, 150)
COLOR_TEXT = (200, 200, 200)
COLOR_ACCENT = (0, 180, 255)
COLOR_PREVIEW = (0, 180, 255, 100)
COLOR_PANEL_BG = (15, 15, 25, 230)


# --- Pattern Registry ---
PATTERNS = {
    "1": {
        "name": "Glider (Spaceship)",
        "cells": [(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)]
    },

    "2": {
        "name": "Pulsar (Oscillator)",
        "cells": [
            (-1, -2), (-1, -3), (-1, -4), (-2, -1), (-3, -1), (-4, -1),
            (-1, 2), (-1, 3), (-1, 4), (-2, 1), (-3, 1), (-4, 1),
            (1, -2), (1, -3), (1, -4), (2, -1), (3, -1), (4, -1),
            (1, 2), (1, 3), (1, 4), (2, 1), (3, 1), (4, 1),
            (-6, -2), (-6, -3), (-6, -4), (-2, -6), (-3, -6), (-4, -6),
            (-6, 2), (-6, 3), (-6, 4), (-2, 6), (-3, 6), (-4, 6),
            (6, -2), (6, -3), (6, -4), (2, -6), (3, -6), (4, -6),
            (6, 2), (6, 3), (6, 4), (2, 6), (3, 6), (4, 6)
        ]
    },

    "3": {
        "name": "Gosper Glider Gun (Factory)",
        "cells": [
            (5, 1), (5, 2), (6, 1), (6, 2),
            (5, 11), (6, 11), (7, 11), (4, 12), (8, 12),
            (3, 13), (9, 13), (3, 14), (9, 14),
            (6, 15), (4, 16), (8, 16), (5, 17), (6, 17),
            (7, 17), (6, 18),
            (3, 21), (4, 21), (5, 21),
            (3, 22), (4, 22), (5, 22), (2, 23), (6, 23),
            (1, 25), (2, 25), (6, 25), (7, 25),
            (3, 35), (4, 35), (3, 36), (4, 36)
        ]
    }
}


# --- Conway's Game of Life Logic ---
MAX_HISTORY = 500


def step_forward(alive_cells, stats, history=None):
    if history is not None:
        history.append((set(alive_cells), stats['gen'], stats['peak']))
        if len(history) > MAX_HISTORY:
            history.pop(0)

    next_cells = update_world(alive_cells)
    alive_cells.clear()
    alive_cells.update(next_cells)
    stats['active'] = alive_cells
    stats['gen'] += 1
    if len(alive_cells) > stats['peak']:
        stats['peak'] = len(alive_cells)


def step_backward(alive_cells, stats, history):
    if not history:
        return False

    prev_cells, prev_gen, prev_peak = history.pop()
    alive_cells.clear()
    alive_cells.update(prev_cells)
    stats['active'] = alive_cells
    stats['gen'] = prev_gen
    stats['peak'] = prev_peak
    return True


def update_world(alive_cells):
    next_alive = set()
    neighbor_counts = {}

    for (r, c) in alive_cells:
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue

                neighbor = (r + dr, c + dc)
                neighbor_counts[neighbor] = (
                    neighbor_counts.get(neighbor, 0) + 1
                )

    for cell, count in neighbor_counts.items():
        if cell in alive_cells:
            if count in (2, 3):
                next_alive.add(cell)
        else:
            if count == 3:
                next_alive.add(cell)

    return next_alive


# --- Drawing the Grid ---
def draw_grid(
    screen,
    alive_cells,
    cell_size,
    offset_x,
    offset_y,
    active_pattern,
    mouse_pos
):
    screen.fill(COLOR_BG)

    start_col = int(-offset_x // cell_size) - 1
    end_col = int((WIDTH - offset_x) // cell_size) + 1
    start_row = int(-offset_y // cell_size) - 1
    end_row = int((HEIGHT - offset_y) // cell_size) + 1

    # Grid lines
    if cell_size > 2:
        for c in range(start_col, end_col):
            x = int(offset_x + c * cell_size)
            pygame.draw.line(
                screen,
                COLOR_GRID,
                (x, 0),
                (x, HEIGHT)
            )

        for r in range(start_row, end_row):
            y = int(offset_y + r * cell_size)
            pygame.draw.line(
                screen,
                COLOR_GRID,
                (0, y),
                (WIDTH, y)
            )

    # Alive cells
    for (r, c) in alive_cells:
        x = int(offset_x + c * cell_size)
        y = int(offset_y + r * cell_size)

        if -cell_size <= x < WIDTH and -cell_size <= y < HEIGHT:
            pygame.draw.rect(
                screen,
                COLOR_ALIVE,
                (
                    x + 1,
                    y + 1,
                    cell_size - 1,
                    cell_size - 1
                )
            )

    # Pattern preview
    if (
        active_pattern
        and mouse_pos[0] < WIDTH
        and mouse_pos[1] < HEIGHT
    ):
        mouse_c = int(
            (mouse_pos[0] - offset_x) // cell_size
        )

        mouse_r = int(
            (mouse_pos[1] - offset_y) // cell_size
        )

        preview_surface = pygame.Surface(
            (cell_size, cell_size),
            pygame.SRCALPHA
        )

        preview_surface.fill(COLOR_PREVIEW)

        for (dr, dc) in PATTERNS[active_pattern]["cells"]:
            x = int(
                offset_x +
                (mouse_c + dc) * cell_size
            )

            y = int(
                offset_y +
                (mouse_r + dr) * cell_size
            )

            if -cell_size <= x < WIDTH and -cell_size <= y < HEIGHT:
                screen.blit(
                    preview_surface,
                    (x, y)
                )


# --- UI Overlays ---
def draw_overlays(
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
    active_pattern
):
    status_str = "PAUSED" if paused else "RUNNING"
    status_color = (
        COLOR_ACCENT
        if paused
        else COLOR_ALIVE
    )

    status_text = font.render(
        f"SYSTEM: {status_str}",
        True,
        status_color
    )

    screen.blit(
        status_text,
        (15, 15)
    )

    # Dynamic Alert Prompt
    if show_stats or show_lib or active_pattern:
        esc_text = font.render(
            "[Esc] Close Menus / Clear Stamp",
            True,
            COLOR_ACCENT
        )

        text_rect = esc_text.get_rect(
            center=(WIDTH // 2, 22)
        )

        screen.blit(
            esc_text,
            text_rect
        )

    # Statistics panel
    if show_stats:
        diagnostics = [
            f"Generation: {stats['gen']}",
            f"Population: {len(stats['active'])}",
            f"Peak Pop:    {stats['peak']}",
            f"Target FPS:  {fps} ([ / ])",
            f"Zoom Level:  {cell_size}px (+/-)",
            f"Camera Pos:  ({int(-offset_x)}, {int(-offset_y)})"
        ]

        panel = pygame.Surface(
            (250, 150),
            pygame.SRCALPHA
        )

        panel.fill(COLOR_PANEL_BG)

        screen.blit(
            panel,
            (10, 40)
        )

        pygame.draw.rect(
            screen,
            COLOR_GRID,
            (10, 40, 250, 150),
            1
        )

        for i, line in enumerate(diagnostics):
            text_surface = font.render(
                line,
                True,
                COLOR_TEXT
            )

            screen.blit(
                text_surface,
                (20, 50 + (i * 22))
            )

    # Pattern library
    if show_lib:
        panel_y = 200 if show_stats else 40

        panel = pygame.Surface(
            (310, 100),
            pygame.SRCALPHA
        )

        panel.fill(COLOR_PANEL_BG)

        screen.blit(
            panel,
            (10, panel_y)
        )

        pygame.draw.rect(
            screen,
            COLOR_GRID,
            (10, panel_y, 310, 100),
            1
        )

        lib_header = font.render(
            "PATTERN LIBRARY:",
            True,
            COLOR_ACCENT
        )

        screen.blit(
            lib_header,
            (20, panel_y + 10)
        )

        for key, item in PATTERNS.items():
            prefix = (
                "-> "
                if active_pattern == key
                else "   "
            )

            pattern_text = font.render(
                f"{prefix}[{key}] {item['name']}",
                True,
                (
                    COLOR_TEXT
                    if active_pattern != key
                    else COLOR_ALIVE
                )
            )

            screen.blit(
                pattern_text,
                (
                    20,
                    panel_y + 32 + (int(key) - 1) * 18
                )
            )

    # Footer
    hint = (
        "Click to stamp pattern | Esc: Cancel"
        if active_pattern
        else
        "S: Stats | L: Library | Left-Click: Draw"
    )

    footer_text = font.render(
        f"Space: Play/Pause | C: Clear Board | "
        f"{hint} | Right-Drag/ Middle Mouse: Pan | F11: Fullscreen",
        True,
        (100, 100, 120)
    )

    screen.blit(
        footer_text,
        (15, HEIGHT - 30)
    )


# --- Keyboard Controls ---
def handle_keyboard(
    event,
    paused,
    fps,
    cell_size,
    alive_cells,
    stats,
    active_pattern,
    show_stats,
    show_lib,
    history=None
):
    if event.key == pygame.K_SPACE:
        paused = not paused

    elif event.key in (pygame.K_RIGHT, pygame.K_n) and paused:
        step_forward(alive_cells, stats, history)

    elif event.key in (pygame.K_LEFT, pygame.K_b) and paused and history is not None:
        step_backward(alive_cells, stats, history)

    elif event.key == pygame.K_c:
        alive_cells.clear()
        stats['gen'] = 0
        stats['peak'] = 0
        if history is not None:
            history.clear()
        paused = True

    elif event.key == pygame.K_RIGHTBRACKET:
        fps = min(60, fps + 2)

    elif event.key == pygame.K_LEFTBRACKET:
        fps = max(1, fps - 2)

    elif event.key == pygame.K_EQUALS:
        cell_size = min(120, cell_size + 4)

    elif event.key == pygame.K_MINUS:
        cell_size = max(4, cell_size - 4)

    elif event.key == pygame.K_s:
        show_stats = not show_stats

    elif event.key == pygame.K_l:
        show_lib = not show_lib

    elif (
        event.key in (
            pygame.K_1,
            pygame.K_2,
            pygame.K_3
        )
        and show_lib
    ):
        active_pattern = chr(event.key)

    elif event.key == pygame.K_ESCAPE:
        active_pattern = None
        show_stats = False
        show_lib = False

    return (
        paused,
        fps,
        cell_size,
        active_pattern,
        show_stats,
        show_lib
    )


# --- Main Program ---
def main():
    global WIDTH, HEIGHT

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

    stats = {
        'gen': 0,
        'peak': 0,
        'active': alive_cells
    }

    paused = True
    history = []

    cell_size = 40
    fps = 10

    offset_x, offset_y = 0, 0

    drawing_mode = None
    panning = False

    active_pattern = None

    show_stats = False
    show_lib = False

    last_mouse_pos = (0, 0)

    # Fullscreen state
    fullscreen = False

    # Remember the last windowed size
    windowed_width = WINDOWED_WIDTH
    windowed_height = WINDOWED_HEIGHT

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
            active_pattern
        )

        for event in pygame.event.get():

            # Quit
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # Window resized / maximized
            elif event.type == pygame.VIDEORESIZE:

                if not fullscreen:
                    WIDTH = max(400, event.w)
                    HEIGHT = max(300, event.h)

                    windowed_width = WIDTH
                    windowed_height = HEIGHT

                    screen = pygame.display.set_mode(
                        (WIDTH, HEIGHT),
                        pygame.RESIZABLE
                    )

            # Keyboard
            elif event.type == pygame.KEYDOWN:

                # F11 = toggle true fullscreen
                if event.key == pygame.K_F11:

                    if not fullscreen:

                        # Remember current window size
                        windowed_width = WIDTH
                        windowed_height = HEIGHT

                        # Enter true fullscreen
                        screen = pygame.display.set_mode(
                            (0, 0),
                            pygame.FULLSCREEN
                        )

                        WIDTH, HEIGHT = screen.get_size()

                        fullscreen = True

                    else:

                        # Return to previous window size
                        WIDTH = windowed_width
                        HEIGHT = windowed_height

                        screen = pygame.display.set_mode(
                            (WIDTH, HEIGHT),
                            pygame.RESIZABLE
                        )

                        fullscreen = False

                else:

                    (
                        paused,
                        fps,
                        cell_size,
                        active_pattern,
                        show_stats,
                        show_lib,
                        history
                    ) = handle_keyboard(
                        event,
                        paused,
                        fps,
                        cell_size,
                        alive_cells,
                        stats,
                        active_pattern,
                        show_stats,
                        show_lib,
                        history
                    )

            # Mouse button pressed
            elif event.type == pygame.MOUSEBUTTONDOWN:

                # Left click = draw / erase
                if event.button == 1:

                    c = int(
                        (mouse_pos[0] - offset_x)
                        // cell_size
                    )

                    r = int(
                        (mouse_pos[1] - offset_y)
                        // cell_size
                    )

                    if active_pattern:

                        for (dr, dc) in PATTERNS[
                            active_pattern
                        ]["cells"]:

                            alive_cells.add(
                                (r + dr, c + dc)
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

            c = int(
                (mouse_pos[0] - offset_x)
                // cell_size
            )

            r = int(
                (mouse_pos[1] - offset_y)
                // cell_size
            )

            if drawing_mode == 1:
                alive_cells.add((r, c))

            elif drawing_mode == 0:

                if (r, c) in alive_cells:
                    alive_cells.remove((r, c))

        # Run simulation
        if not paused:
            step_forward(alive_cells, stats, history)

        pygame.display.flip()

        clock.tick(
            fps if not paused else 60
        )


if __name__ == "__main__":
    main()