"""Synthetic tests for ColorTable rendering regression.

These tests verify that ColorTable with a theme produces output whose
structure matches expectations — specifically that the very first character
of the rendered string is the themed junction/border character and NOT a
bare color escape sequence prepended to the whole output.
"""

from __future__ import annotations

from prettytable.colortable import RESET_CODE, ColorTable, Theme, Themes


def _make_ocean_table(title=None, header=True):
    """Helper to build a small ColorTable with OCEAN theme."""
    table = ColorTable(("A", "B", "C"), theme=Themes.OCEAN)
    if title:
        table.title = title
    table.header = header
    table.add_row([1, 2, 3])
    return table


class TestColorTableOutputPrefix:
    """The rendered string of a themed ColorTable must not have a spurious
    leading ANSI color code that duplicates what the structural characters
    already emit."""

    def test_no_title_no_leading_default_color(self):
        """Without a title, the output should start with the junction color,
        not the default/text color."""
        table = _make_ocean_table()
        result = table.get_string()
        # OCEAN junction_color is \x1b[36m – the first char sequence should be
        # the junction character wrapped in its own color, not the default color.
        assert result.startswith(Themes.OCEAN.junction_color), (
            f"Output should start with junction color {Themes.OCEAN.junction_color!r}, "
            f"but starts with {result[:20]!r}"
        )

    def test_with_title_no_leading_default_color(self):
        """With a title, the output should still start with the junction color
        for the top border, not a bare default color."""
        table = _make_ocean_table(title="Test Title")
        result = table.get_string()
        assert result.startswith(Themes.OCEAN.junction_color), (
            f"Output should start with junction color, "
            f"but starts with {result[:20]!r}"
        )

    def test_themed_output_structure_matches_plain(self):
        """Stripping all ANSI codes from a themed ColorTable should yield the
        same structural characters as a plain (DEFAULT-themed) ColorTable
        with ANSI codes stripped."""
        import re
        ansi_re = re.compile(r"\x1b\[[0-9;]*m")

        themed = ColorTable(("X", "Y"), theme=Themes.OCEAN)
        themed.add_row(["a", "b"])

        plain = ColorTable(("X", "Y"))  # DEFAULT theme, no colors
        plain.add_row(["a", "b"])

        themed_clean = ansi_re.sub("", themed.get_string())
        plain_clean = ansi_re.sub("", plain.get_string())
        assert themed_clean == plain_clean, (
            "After stripping ANSI codes, themed and plain tables should be identical.\n"
            f"Themed (stripped): {themed_clean!r}\n"
            f"Plain  (stripped): {plain_clean!r}"
        )

    def test_default_color_not_duplicated_at_start(self):
        """The default_color code should not appear as the very first escape
        sequence if it's already emitted by the first structural character."""
        table = _make_ocean_table()
        result = table.get_string()
        default_color = Themes.OCEAN.default_color  # \x1b[96m
        # The output must not begin with the bare default color; the first
        # escape should be the junction_color wrapping the '+' character.
        assert not result.startswith(default_color), (
            f"Output must not start with bare default_color {default_color!r}"
        )

    def test_custom_theme_rendering_no_extra_prefix(self):
        """A fully custom theme should not inject extra color codes at the
        beginning of the rendered output."""
        theme = Theme(
            default_color="35",
            vertical_color="32",
            horizontal_color="33",
            junction_color="34",
        )
        table = ColorTable(("Col1",), theme=theme)
        table.add_row(["val"])
        result = table.get_string()
        # Should start with junction_color (\x1b[34m), not default_color (\x1b[35m)
        assert result.startswith(theme.junction_color), (
            f"Expected start {theme.junction_color!r}, got {result[:20]!r}"
        )
