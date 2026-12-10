"""Conway's Game of Life - entry point and main event loop.

Run with:  python conway.py
"""

import sys

import pygame

from config import MIN_HEIGHT, MIN_WIDTH, WINDOWED_HEIGHT, WINDOWED_WIDTH
from patterns import PATTERNS
from simulation import stamp_pattern, update_world
from ui import draw_grid, draw_overlays, handle_keyboard
from viewport import screen_to_cell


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

    last_mouse_pos = (0, 0)

    # Current window size (kept in sync with the screen)
    width, height = WINDOWED_WIDTH, WINDOWED_HEIGHT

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
                    width = max(MIN_WIDTH, event.w)
                    height = max(MIN_HEIGHT, event.h)

                    windowed_width = width
                    windowed_height = height

                    screen = pygame.display.set_mode(
                        (width, height),
                        pygame.RESIZABLE
                    )

            # Keyboard
            elif event.type == pygame.KEYDOWN:

                # F11 = toggle true fullscreen
                if event.key == pygame.K_F11:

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

                else:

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

            if drawing_mode == 1:
                alive_cells.add((r, c))

            elif drawing_mode == 0:

                if (r, c) in alive_cells:
                    alive_cells.remove((r, c))

        # Run simulation
        if not paused:

            alive_cells = update_world(
                alive_cells
            )

            stats['active'] = alive_cells
            stats['gen'] += 1

            if len(alive_cells) > stats['peak']:
                stats['peak'] = len(alive_cells)

        pygame.display.flip()

        clock.tick(
            fps if not paused else 60
        )


if __name__ == "__main__":
    main()
