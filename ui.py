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
    rules=None,
    can_step_back=False,
    status_message=None,
):
    width, height = screen.get_size()

    if rules is None:
        rules = DEFAULT_RULES

    rules_label = f"RULES: {rules}"
    status_str = "SYSTEM: RUNNING"
    if paused:
        status_str = "PAUSED | N: Next"
        if can_step_back:
            status_str += "  P: Back"
            # Leave both 15-pixel margins and the gap before the rules.
            available = width - 2 * 15 - 12 - font.size(rules_label)[0]
            if font.size(status_str)[0] > available:
                status_str = "PAUSED | N+ P-"
    status_color = (
        COLOR_ACCENT
        if paused
        else COLOR_ALIVE
    )

    status_text = font.render(
        status_str,
        True,
        status_color
    )

    screen.blit(
        status_text,
        (15, 15)
    )

    # Active rule indicator (visible independently of the statistics panel)
    rules_color = COLOR_ACCENT if rules != DEFAULT_RULES else COLOR_TEXT
    rules_text = font.render(
        rules_label,
        True,
        rules_color
    )
    rules_x = max(15 + status_text.get_width() + 12, width - rules_text.get_width() - 15)
    screen.blit(
        rules_text,
        (rules_x, 15)
    )

    # Dynamic Alert Prompt
    if show_stats or show_lib or active_pattern:
        esc_text = font.render(
            "[Esc] Close Menus / Clear Stamp",
            True,
            COLOR_ACCENT
        )

        left_edge = 15 + status_text.get_width() + 12
        right_edge = rules_x - 12
        text_rect = esc_text.get_rect(center=(width // 2, 22))
        if text_rect.left < left_edge or text_rect.right > right_edge:
            text_rect.centery = 38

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

    # Status feedback banner (e.g. state exported / imported)
    if status_message:
        msg_surface = font.render(status_message, True, COLOR_ALIVE)
        screen.blit(msg_surface, (15, height - 68))

    # Footer
    hint = (
        "Click to stamp pattern | Esc: Cancel"
        if active_pattern
        else
        "S: Stats | L: Library | Left-Click: Draw"
    )

    footer_line_1 = font.render(
        f"Space: Play/Pause | C: Clear Board | R: Rules | "
        f"E: Export | I: Import | F11: Fullscreen",
        True,
        (100, 100, 120)
    )
    footer_line_2 = font.render(
        f"{hint} | Right-Drag/ Middle Mouse: Pan",
        True,
        (100, 100, 120)
    )

    screen.blit(
        footer_line_1,
        (15, height - 44)
    )
    screen.blit(
        footer_line_2,
        (15, height - 24)
    )


def _wrap_text(text, font, max_width):
    """Split text into lines that fit within max_width pixels."""
    if not text:
        return [""]

    words = text.split(" ")
    lines = []
    current = words[0]

    for word in words[1:]:
        candidate = f"{current} {word}"
        if font.size(candidate)[0] <= max_width:
            current = candidate
        else:
            lines.append(current)
            current = word

    lines.append(current)
    return lines


def draw_rules_editor(screen, font, rules_input, rule_error):
    """Draw the popup used to type and apply a custom rule string."""
    width, height = screen.get_size()

    margin = 12
    padding_x = 14
    padding_y = 12
    line_height = max(18, font.get_linesize() + 2)

    panel_w = min(460, max(160, width - 2 * margin))
    inner_w = max(80, panel_w - 2 * padding_x)

    title_lines = _wrap_text(
        "CUSTOM RULES (e.g. B36/S23 for HighLife):",
        font,
        inner_w
    )
    input_line = rules_input + "_"
    if rule_error:
        footer_lines = _wrap_text(rule_error, font, inner_w)
        footer_color = COLOR_ERROR
    else:
        footer_lines = _wrap_text(
            "Enter: Apply | Esc: Cancel | Clear + Enter: Reset to B3/S23",
            font,
            inner_w
        )
        footer_color = (100, 100, 120)

    total_lines = len(title_lines) + 1 + len(footer_lines)
    panel_h = min(
        max(height - 2 * margin, line_height + 2 * padding_y),
        padding_y * 2 + total_lines * line_height + 6
    )
    panel_x = max(margin, (width - panel_w) // 2)
    panel_y = max(margin, (height - panel_h) // 2)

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

    y = panel_y + padding_y
    clip_rect = pygame.Rect(panel_x + padding_x, panel_y + padding_y, inner_w, max(0, panel_h - 2 * padding_y))
    prev_clip = screen.get_clip()
    screen.set_clip(clip_rect)
    try:
        for line in title_lines:
            screen.blit(font.render(line, True, COLOR_ACCENT), (panel_x + padding_x, y))
            y += line_height

        y += 2
        screen.blit(font.render(input_line, True, COLOR_TEXT), (panel_x + padding_x, y))
        y += line_height + 4

        for line in footer_lines:
            screen.blit(font.render(line, True, footer_color), (panel_x + padding_x, y))
            y += line_height
    finally:
        screen.set_clip(prev_clip)


def draw_state_dialog(screen, font, mode, path_input, state_error):
    """Draw the popup used to export or import a simulation state file."""
    width, height = screen.get_size()

    margin = 12
    padding_x = 14
    padding_y = 12
    line_height = max(18, font.get_linesize() + 2)

    panel_w = min(500, max(180, width - 2 * margin))
    inner_w = max(80, panel_w - 2 * padding_x)

    action = "EXPORT" if mode == "export" else "IMPORT"
    title_lines = _wrap_text(
        f"{action} SIMULATION STATE (JSON file path):",
        font,
        inner_w
    )
    input_line = path_input + "_"
    if state_error:
        footer_lines = _wrap_text(state_error, font, inner_w)
        footer_color = COLOR_ERROR
    else:
        verb = "Save" if mode == "export" else "Load"
        footer_lines = _wrap_text(
            f"Enter: {verb} | Esc: Cancel",
            font,
            inner_w
        )
        footer_color = (100, 100, 120)

    total_lines = len(title_lines) + 1 + len(footer_lines)
    panel_h = min(
        max(height - 2 * margin, line_height + 2 * padding_y),
        padding_y * 2 + total_lines * line_height + 6
    )
    panel_x = max(margin, (width - panel_w) // 2)
    panel_y = max(margin, (height - panel_h) // 2)

    panel = pygame.Surface(
        (panel_w, panel_h),
        pygame.SRCALPHA
    )
    panel.fill(COLOR_PANEL_BG)
    screen.blit(panel, (panel_x, panel_y))
    pygame.draw.rect(
        screen,
        COLOR_ACCENT,
        (panel_x, panel_y, panel_w, panel_h),
        1
    )

    y = panel_y + padding_y
    clip_rect = pygame.Rect(
        panel_x + padding_x,
        panel_y + padding_y,
        inner_w,
        max(0, panel_h - 2 * padding_y),
    )
    prev_clip = screen.get_clip()
    screen.set_clip(clip_rect)
    try:
        for line in title_lines:
            screen.blit(font.render(line, True, COLOR_ACCENT), (panel_x + padding_x, y))
            y += line_height

        y += 2
        screen.blit(font.render(input_line, True, COLOR_TEXT), (panel_x + padding_x, y))
        y += line_height + 4

        for line in footer_lines:
            screen.blit(font.render(line, True, footer_color), (panel_x + padding_x, y))
            y += line_height
    finally:
        screen.set_clip(prev_clip)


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
