#!/usr/bin/env python3
"""
Civilization Probability Calculator — Interactive TUI

Keyboard-driven, htop-style terminal interface. No external dependencies.

Controls:
  j/k or arrows   navigate factors
  h/l or arrows   adjust value (H/L for big steps)
  Enter            type a custom value
  1/2/3            load preset scenario
  g/G              jump to top/bottom
  q                quit
"""

import curses
import locale

from layers import LAYERS
from calc import build_flat_factors, preset_values, compute, bar_position, step_value
from fmt import fmt, fmt_pct, fmt_log

locale.setlocale(locale.LC_ALL, "")


# ── Drawing helpers ──────────────────────────────────────────────────────

def safe_addstr(win, y, x, text, attr=0):
    max_y, max_x = win.getmaxyx()
    if y < 0 or y >= max_y or x >= max_x:
        return
    avail = max_x - x - 1
    if avail <= 0:
        return
    try:
        win.addnstr(y, x, text, avail, attr)
    except curses.error:
        pass


def draw_hline(win, y, x, ch, length, attr=0):
    max_y, max_x = win.getmaxyx()
    if y < 0 or y >= max_y:
        return
    for i in range(length):
        if x + i >= max_x - 1:
            break
        try:
            win.addch(y, x + i, ch, attr)
        except curses.error:
            pass


# ── Color setup ──────────────────────────────────────────────────────────

def init_colors():
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_MAGENTA, -1)   # Cosmic
    curses.init_pair(2, curses.COLOR_CYAN, -1)       # Planetary
    curses.init_pair(3, curses.COLOR_YELLOW, -1)     # Stability
    curses.init_pair(4, curses.COLOR_RED, -1)        # Abiogenesis
    curses.init_pair(5, curses.COLOR_BLUE, -1)       # Complex
    curses.init_pair(6, curses.COLOR_GREEN, -1)      # Intelligence
    curses.init_pair(7, curses.COLOR_WHITE, -1)      # Technology
    curses.init_pair(10, curses.COLOR_BLACK, curses.COLOR_CYAN)    # selected row
    curses.init_pair(11, curses.COLOR_BLACK, curses.COLOR_GREEN)   # bar filled
    bg = 236 if curses.COLORS >= 256 else curses.COLOR_BLACK
    curses.init_pair(12, curses.COLOR_WHITE, bg)                   # bar empty
    curses.init_pair(13, curses.COLOR_GREEN, -1)     # positive
    curses.init_pair(14, curses.COLOR_RED, -1)       # negative
    curses.init_pair(15, curses.COLOR_YELLOW, -1)    # accent
    curses.init_pair(16, curses.COLOR_BLACK, curses.COLOR_YELLOW)  # status bar
    curses.init_pair(17, curses.COLOR_CYAN, -1)      # dim info


# ── Draw: left panel (factors) ───────────────────────────────────────────

def build_rows(flat):
    """Build display rows: 'header' or 'factor' entries."""
    rows = []
    for li, layer in enumerate(LAYERS):
        rows.append(("header", li, layer["name"], layer["desc"], layer["color_idx"]))
        for fi, f in enumerate(layer["factors"]):
            flat_idx = next(i for i, ff in enumerate(flat) if ff[0] == li and ff[1] == fi)
            rows.append(("factor", flat_idx, f))
    return rows


def draw_left(stdscr, rows, flat, values, cursor, scroll_offset,
              body_top, body_h, left_w, input_mode, input_buf):
    A_BOLD = curses.A_BOLD
    A_DIM = curses.A_DIM
    bar_w = max(8, left_w - 42)

    for ri in range(scroll_offset, min(len(rows), scroll_offset + body_h)):
        dy = body_top + (ri - scroll_offset)
        row = rows[ri]

        if row[0] == "header":
            _, li, name, desc, cidx = row
            safe_addstr(stdscr, dy, 1, f"  Layer {li+1}: {name}",
                       curses.color_pair(cidx) | A_BOLD)
            safe_addstr(stdscr, dy, 28, f"  {desc}",
                       curses.color_pair(cidx) | A_DIM)

        elif row[0] == "factor":
            flat_idx = row[1]
            key, desc, lo, mid, hi, is_log = row[2]
            val = values[key]
            selected = (flat_idx == cursor)
            cidx = LAYERS[flat[flat_idx][0]]["color_idx"]

            if selected:
                attr_label = curses.color_pair(10) | A_BOLD
                attr_val = curses.color_pair(10) | A_BOLD
                safe_addstr(stdscr, dy, 1, " " * (left_w - 2), curses.color_pair(10))
                marker = ">"
            else:
                attr_label = curses.color_pair(cidx)
                attr_val = curses.A_NORMAL
                marker = " "

            safe_addstr(stdscr, dy, 1, marker, attr_label)
            safe_addstr(stdscr, dy, 3, desc[:26].ljust(26), attr_label)

            # Progress bar
            bar_x = 30
            filled = bar_position(val, lo, hi, is_log, bar_w)
            for bi in range(bar_w):
                a = curses.color_pair(11) if bi < filled else curses.color_pair(12)
                try:
                    stdscr.addch(dy, bar_x + bi, ord(" "), a)
                except curses.error:
                    pass

            # Value
            val_x = bar_x + bar_w + 1
            val_str = (input_buf + "_") if (selected and input_mode) else fmt(val)
            safe_addstr(stdscr, dy, val_x, val_str.ljust(14), attr_val)

    # Scroll indicators
    if scroll_offset > 0:
        safe_addstr(stdscr, body_top, left_w - 3, " ^ ", curses.color_pair(15))
    if scroll_offset + body_h < len(rows):
        safe_addstr(stdscr, body_top + body_h - 1, left_w - 3, " v ", curses.color_pair(15))


# ── Draw: right panel (results) ──────────────────────────────────────────

def draw_right(stdscr, values, right_x, right_w, body_top, max_y):
    A_BOLD = curses.A_BOLD
    A_DIM = curses.A_DIM

    candidate_stars, per_star_prob, expected, layer_probs = compute(values)
    ry = body_top

    # Hero: expected civilizations
    safe_addstr(stdscr, ry, right_x + 1, "EXPECTED CIVILIZATIONS",
               curses.color_pair(15) | A_BOLD)
    ry += 1
    draw_hline(stdscr, ry, right_x + 1, curses.ACS_HLINE, right_w - 2,
              curses.color_pair(15))
    ry += 1

    result_color = curses.color_pair(13 if expected >= 1 else 14) | A_BOLD
    safe_addstr(stdscr, ry, right_x + 2, fmt(expected), result_color)
    ry += 1

    safe_addstr(stdscr, ry, right_x + 2, f"log10 = {fmt_log(expected)}",
               curses.color_pair(17))
    ry += 1

    # Interpretation
    if expected >= 1:
        n_galaxies = 2e12
        civs = expected / n_galaxies
        if civs >= 1:
            safe_addstr(stdscr, ry, right_x + 2, f"~{fmt(civs)} per galaxy",
                       curses.color_pair(13))
        else:
            safe_addstr(stdscr, ry, right_x + 2, f"1 per {fmt(n_galaxies / expected)} galaxies",
                       curses.color_pair(13))
    elif expected > 0:
        safe_addstr(stdscr, ry, right_x + 2, f"1 in {fmt(1.0 / expected)} universes",
                   curses.color_pair(14))
    else:
        safe_addstr(stdscr, ry, right_x + 2, "Effectively zero", curses.color_pair(14))
    ry += 2

    # Layer breakdown
    safe_addstr(stdscr, ry, right_x + 1, "LAYER BREAKDOWN", curses.color_pair(15) | A_BOLD)
    ry += 1
    draw_hline(stdscr, ry, right_x + 1, curses.ACS_HLINE, right_w - 2,
              curses.color_pair(15))
    ry += 1

    for li, layer in enumerate(LAYERS):
        if ry >= max_y - 8:
            break
        cidx = layer["color_idx"]
        lp = layer_probs[li]
        name = layer["name"][:20]
        val_str = fmt(lp) if layer.get("is_count") else fmt_pct(lp)
        attr = A_BOLD if layer.get("is_count") else curses.A_NORMAL
        safe_addstr(stdscr, ry, right_x + 2, f"{name:<20}", curses.color_pair(cidx))
        safe_addstr(stdscr, ry, right_x + 23, val_str, attr)
        ry += 1

    ry += 1
    if ry < max_y - 6:
        safe_addstr(stdscr, ry, right_x + 2, f"Stars:    {fmt(candidate_stars)}",
                   curses.color_pair(17))
        ry += 1
        safe_addstr(stdscr, ry, right_x + 2, f"P/star:   {fmt(per_star_prob)}",
                   curses.color_pair(17))
        ry += 1

    # Scenario comparison
    ry += 1
    if ry < max_y - 5:
        safe_addstr(stdscr, ry, right_x + 1, "SCENARIOS", curses.color_pair(15) | A_BOLD)
        ry += 1
        draw_hline(stdscr, ry, right_x + 1, curses.ACS_HLINE, right_w - 2,
                  curses.color_pair(15))
        ry += 1

        scenarios = [
            ("Pessimistic", 0, curses.color_pair(14)),
            ("Best Guess",  1, curses.color_pair(3)),
            ("Optimistic",  2, curses.color_pair(13)),
            ("* Custom",   -1, curses.color_pair(17) | A_BOLD),
        ]
        for label, sidx, attr in scenarios:
            if ry >= max_y - 2:
                break
            se = expected if sidx < 0 else compute(preset_values(sidx))[2]
            safe_addstr(stdscr, ry, right_x + 2, f"{label:<14}", attr)
            safe_addstr(stdscr, ry, right_x + 17, f"{fmt(se):>18}", attr)
            safe_addstr(stdscr, ry, right_x + 36, f" ({fmt_log(se)})", attr | A_DIM)
            ry += 1


# ── Main loop ────────────────────────────────────────────────────────────

def main(stdscr):
    curses.curs_set(0)
    init_colors()
    stdscr.timeout(50)

    A_BOLD = curses.A_BOLD
    A_DIM = curses.A_DIM
    A_REV = curses.A_REVERSE

    flat = build_flat_factors()
    rows = build_rows(flat)
    values = preset_values(1)
    cursor = 0
    scroll_offset = 0
    input_mode = False
    input_buf = ""
    current_preset = 1  # 0/1/2 or -1 for custom

    while True:
        stdscr.erase()
        max_y, max_x = stdscr.getmaxyx()

        if max_y < 10 or max_x < 40:
            safe_addstr(stdscr, 0, 0, "Terminal too small", A_BOLD)
            stdscr.refresh()
            if stdscr.getch() == ord("q"):
                break
            continue

        # Layout
        left_w = min(max(max_x * 55 // 100, 48), max_x - 30)
        right_w = max_x - left_w - 1
        right_x = left_w + 1
        body_top = 3
        body_h = max_y - body_top - 2

        # ── Top bar ──────────────────────────────────────────────
        title = " CIVILIZATION PROBABILITY CALCULATOR "
        safe_addstr(stdscr, 0, 0, " " * max_x, curses.color_pair(16))
        safe_addstr(stdscr, 0, max(0, (max_x - len(title)) // 2), title,
                   curses.color_pair(16) | A_BOLD)

        safe_addstr(stdscr, 1, 0, " " * max_x, curses.color_pair(16))
        px = 1
        for i, pl in enumerate(["1:Pessimistic", "2:Best Guess", "3:Optimistic"]):
            attr = curses.color_pair(16) | A_BOLD | A_REV if i == current_preset else curses.color_pair(16)
            safe_addstr(stdscr, 1, px, f" {pl} ", attr)
            px += len(pl) + 3

        help_text = "j/k:nav  h/l:adjust  Enter:type  1/2/3:preset  q:quit"
        safe_addstr(stdscr, 1, max(0, max_x - len(help_text) - 1), help_text,
                   curses.color_pair(16))

        draw_hline(stdscr, 2, 0, curses.ACS_HLINE, max_x, curses.color_pair(15))

        # ── Vertical divider ─────────────────────────────────────
        for dy in range(body_top, max_y - 1):
            try:
                stdscr.addch(dy, left_w, curses.ACS_VLINE, curses.color_pair(15) | A_DIM)
            except curses.error:
                pass

        # ── Scroll tracking ──────────────────────────────────────
        cursor_row = next(
            (ri for ri, r in enumerate(rows) if r[0] == "factor" and r[1] == cursor), 0
        )
        if cursor_row < scroll_offset:
            scroll_offset = cursor_row
        if cursor_row >= scroll_offset + body_h:
            scroll_offset = cursor_row - body_h + 1
        scroll_offset = max(0, min(scroll_offset, max(0, len(rows) - body_h)))

        # ── Panels ───────────────────────────────────────────────
        draw_left(stdscr, rows, flat, values, cursor, scroll_offset,
                 body_top, body_h, left_w, input_mode, input_buf)
        draw_right(stdscr, values, right_x, right_w, body_top, max_y)

        # ── Status bar ───────────────────────────────────────────
        status_y = max_y - 1
        safe_addstr(stdscr, status_y, 0, " " * max_x, curses.color_pair(16))
        if input_mode:
            safe_addstr(stdscr, status_y, 1,
                       " EDIT: type value, Enter to confirm, Esc to cancel ",
                       curses.color_pair(16) | A_BOLD)
        else:
            f = flat[cursor]
            lo, hi = f[4], f[6]
            safe_addstr(stdscr, status_y, 1,
                       f" {f[2]}  range: [{fmt(lo)} .. {fmt(hi)}]  val: {fmt(values[f[2]])} ",
                       curses.color_pair(16))

        stdscr.refresh()

        # ── Input handling ───────────────────────────────────────
        key = stdscr.getch()
        if key == -1:
            continue

        if input_mode:
            if key == 27:  # Escape
                input_mode = False
                input_buf = ""
            elif key in (10, 13, curses.KEY_ENTER):
                input_mode = False
                try:
                    v = float(input_buf)
                    if v >= 0:
                        values[flat[cursor][2]] = v
                        current_preset = -1
                except ValueError:
                    pass
                input_buf = ""
            elif key in (curses.KEY_BACKSPACE, 127, 8):
                input_buf = input_buf[:-1]
            elif 32 <= key < 127 and chr(key) in "0123456789.eE-+":
                input_buf += chr(key)
            continue

        # Normal mode
        if key == ord("q"):
            break
        elif key in (ord("j"), curses.KEY_DOWN):
            cursor = min(cursor + 1, len(flat) - 1)
        elif key in (ord("k"), curses.KEY_UP):
            cursor = max(cursor - 1, 0)
        elif key in (ord("l"), curses.KEY_RIGHT):
            f = flat[cursor]
            values[f[2]] = step_value(values[f[2]], f[4], f[6], f[7], 1)
            current_preset = -1
        elif key in (ord("h"), curses.KEY_LEFT):
            f = flat[cursor]
            values[f[2]] = step_value(values[f[2]], f[4], f[6], f[7], -1)
            current_preset = -1
        elif key == ord("L"):
            f = flat[cursor]
            for _ in range(5):
                values[f[2]] = step_value(values[f[2]], f[4], f[6], f[7], 1)
            current_preset = -1
        elif key == ord("H"):
            f = flat[cursor]
            for _ in range(5):
                values[f[2]] = step_value(values[f[2]], f[4], f[6], f[7], -1)
            current_preset = -1
        elif key in (10, 13, curses.KEY_ENTER):
            input_mode = True
            input_buf = ""
        elif key == ord("1"):
            values = preset_values(0)
            current_preset = 0
        elif key == ord("2"):
            values = preset_values(1)
            current_preset = 1
        elif key == ord("3"):
            values = preset_values(2)
            current_preset = 2
        elif key == ord("g"):
            cursor = 0
        elif key == ord("G"):
            cursor = len(flat) - 1


if __name__ == "__main__":
    curses.wrapper(main)
