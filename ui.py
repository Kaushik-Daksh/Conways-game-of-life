"""Everything that draws to the screen, plus keyboard handling."""

import pygame

from config import (
    COLOR_ACCENT,
    COLOR_ALIVE,
    COLOR_BG,
    COLOR_ERROR,
    COLOR_GRID,
    COLOR_PANEL_BG,
    COLOR_PREVIEW,
    COLOR_TEXT,
)
from patterns import PATTERNS
from simulation import DEFAULT_RULES, format_rules
from viewport import screen_to_cell


def draw_grid(
    screen,
    alive_cells,
    cell_size,
    offset_x,
    offset_y,
    active_pattern,
    mouse_pos
):
    width, height = screen.get_size()

    screen.fill(COLOR_BG)

    start_col = int(-offset_x // cell_size) - 1
    end_col = int((width - offset_x) // cell_size) + 1
    start_row = int(-offset_y // cell_size) - 1
    end_row = int((height - offset_y) // cell_size) + 1

    # Grid lines
    if cell_size > 2:
        for c in range(start_col, end_col):
            x = int(offset_x + c * cell_size)
            pygame.draw.line(
                screen,
                COLOR_GRID,
                (x, 0),
                (x, height)
            )

        for r in range(start_row, end_row):
            y = int(offset_y + r * cell_size)
            pygame.draw.line(
                screen,
                COLOR_GRID,
                (0, y),
                (width, y)
            )

    # Alive cells
    for (r, c) in alive_cells:
        x = int(offset_x + c * cell_size)
        y = int(offset_y + r * cell_size)

        if -cell_size <= x < width and -cell_size <= y < height:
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
        and mouse_pos[0] < width
        and mouse_pos[1] < height
    ):
        mouse_r, mouse_c = screen_to_cell(
            mouse_pos, offset_x, offset_y, cell_size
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

            if -cell_size <= x < width and -cell_size <= y < height:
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
    active_pattern,
    rules=None
):
    width, height = screen.get_size()

    if rules is None:
        rules = DEFAULT_RULES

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
            center=(width // 2, 22)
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
            f"Camera Pos:  ({int(-offset_x)}, {int(-offset_y)})",
            f"Rules:       {rules}"
        ]

        panel = pygame.Surface(
            (250, 172),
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
            (10, 40, 250, 172),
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
        panel_y = 220 if show_stats else 40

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
        f"Space: Play/Pause | C: Clear Board | R: Rules | "
        f"{hint} | Right-Drag/ Middle Mouse: Pan | F11: Fullscreen",
        True,
        (100, 100, 120)
    )

    screen.blit(
        footer_text,
        (15, height - 30)
    )


def draw_rules_editor(screen, font, rules_input, rule_error):
    """Draw the popup used to type and apply a custom rule string."""
    width, height = screen.get_size()

    panel_w, panel_h = 460, 96
    panel_x = max(10, (width - panel_w) // 2)
    panel_y = max(10, (height - panel_h) // 2)

    panel = pygame.Surface(
        (panel_w, panel_h),
        pygame.SRCALPHA
    )

    panel.fill(COLOR_PANEL_BG)

    screen.blit(
        panel,
        (panel_x, panel_y)
    )

    pygame.draw.rect(
        screen,
        COLOR_ACCENT,
        (panel_x, panel_y, panel_w, panel_h),
        1
    )

    title = font.render(
        "CUSTOM RULES (e.g. B36/S23 for HighLife):",
        True,
        COLOR_ACCENT
    )

    screen.blit(
        title,
        (panel_x + 15, panel_y + 12)
    )

    input_text = font.render(
        rules_input + "_",
        True,
        COLOR_TEXT
    )

    screen.blit(
        input_text,
        (panel_x + 15, panel_y + 34)
    )

    if rule_error:
        error_text = font.render(
            rule_error,
            True,
            COLOR_ERROR
        )

        screen.blit(
            error_text,
            (panel_x + 15, panel_y + 54)
        )
    else:
        hint = font.render(
            "Enter: Apply | Esc: Cancel | Clear + Enter: Reset to B3/S23",
            True,
            (100, 100, 120)
        )

        screen.blit(
            hint,
            (panel_x + 15, panel_y + 56)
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
    show_lib
):
    if event.key == pygame.K_SPACE:
        paused = not paused

    elif event.key == pygame.K_c:
        alive_cells.clear()
        stats['gen'] = 0
        stats['peak'] = 0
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
