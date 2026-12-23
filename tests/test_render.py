"""Rendering helpers: ANSI-aware width, tables and colour policy."""

from __future__ import annotations

from csv_surgeon import render


def test_visible_len_ignores_ansi():
    painted = render.paint("abc", render.RED, enabled=True)
    assert render.visible_len(painted) == 3
    assert render.visible_len("abc") == 3


def test_paint_disabled_is_a_noop():
    assert render.paint("abc", render.RED, enabled=False) == "abc"


def test_strip_ansi():
    assert render.strip_ansi(render.paint("x", render.BOLD, render.CYAN)) == "x"


def test_pad_left_and_right():
    assert render.pad("ab", 4) == "ab  "
    assert render.pad("ab", 4, "right") == "  ab"
    assert render.pad("ab", 4, "center") == " ab "
    assert render.pad("abcdef", 3) == "abcdef"


def test_table_columns_line_up():
    text = render.table(["A", "BB"], [["1", "2"]], enabled=False)
    lines = text.splitlines()
    assert len(lines) == 4
    assert all(render.visible_len(line) > 0 for line in lines)


def test_table_truncates_long_cells():
    text = render.table(["H"], [["x" * 50]], max_widths=[10], enabled=False)
    assert "\u2026" in text
    assert "x" * 50 not in text


def test_rule_has_the_requested_width():
    assert render.visible_len(render.rule(12, enabled=False)) == 12
    assert render.rule(0) == ""


def test_stacked_bar_fills_exactly_the_width():
    bar = render.stacked_bar([(2, render.RED), (7, render.YELLOW), (2, render.BLUE)], width=20)
    assert render.visible_len(bar) == 20
    assert bar.count("\u2588") == 20  # the segments add up to the full bar


def test_stacked_bar_skips_empty_segments():
    bar = render.stacked_bar([(0, render.RED), (5, render.GREEN), (0, render.BLUE)], width=10,
                             enabled=False)
    assert bar == "\u2588" * 10


def test_stacked_bar_without_data_is_an_empty_track():
    assert render.stacked_bar([], width=6, enabled=False) == "\u2591" * 6
    assert render.stacked_bar([(0, render.RED)], width=6, enabled=False) == "\u2591" * 6


def test_stacked_bar_custom_glyphs_keep_segments_apart_in_monochrome():
    bar = render.stacked_bar(
        [(1, render.RED, "\u2588"), (1, render.YELLOW, "\u2593")], width=4, enabled=False
    )
    assert bar == "\u2588\u2588\u2593\u2593"


def test_dot_is_a_grey_separator():
    assert render.dot(enabled=False) == " \u00b7 "
    assert render.visible_len(render.dot(enabled=True)) == 3


def test_colour_disabled_by_no_color(monkeypatch):
    monkeypatch.setenv("NO_COLOR", "1")
    monkeypatch.delenv("FORCE_COLOR", raising=False)
    assert not render.colour_enabled()


def test_colour_forced_by_force_color(monkeypatch):
    monkeypatch.delenv("NO_COLOR", raising=False)
    monkeypatch.setenv("FORCE_COLOR", "1")
    assert render.colour_enabled()


def test_severity_palette_covers_every_severity():
    assert set(render.SEVERITY_COLOUR) == {"error", "warn", "info"}
    assert set(render.SEVERITY_LABEL) == {"error", "warn", "info"}
