from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import pathops
from ufoLib2.objects import Glyph

from scripts.feature.calt.tag import CUSTOM_TAGS
from scripts.font_ops.fonttools import load_font
from scripts.font_ops.nerd_font import NerdFontVariant

if TYPE_CHECKING:
    from fontTools.designspaceLib import DesignSpaceDocument

CUTOUT_TAGS = {"data", "debug", "figure", "info", "save"}
ICON_SLOT_WIDTH_RATIO = 1.0
INSET_ICON_WIDTH_RATIO = 0.94
ICON_WIDTH_OVERRIDES = {"info": 1.10}
ICON_LEFT_SHIFT_RATIO = 0.10


def _inset_window(cell_width: float) -> pathops.Path:
    half_width = cell_width * ICON_SLOT_WIDTH_RATIO / 2
    half_height = cell_width * 0.55
    radius = cell_width * 0.10
    window = pathops.Path()
    window.moveTo(-half_width + radius, -half_height)
    window.lineTo(half_width - radius, -half_height)
    window.quadTo(half_width, -half_height, half_width, -half_height + radius)
    window.lineTo(half_width, half_height - radius)
    window.quadTo(half_width, half_height, half_width - radius, half_height)
    window.lineTo(-half_width + radius, half_height)
    window.quadTo(-half_width, half_height, -half_width, half_height - radius)
    window.lineTo(-half_width, -half_height + radius)
    window.quadTo(-half_width, -half_height, -half_width + radius, -half_height)
    window.close()
    return window


def add_custom_tag_icons(
    designspace: DesignSpaceDocument, source_dir: Path = Path("sources")
) -> None:
    """Draw Nerd Font symbols and the leading cap in one tag glyph."""
    icon_font_path = NerdFontVariant("Mono").base_path(source_dir)
    icons = {}
    with load_font(icon_font_path) as icon_font:
        cmap = icon_font.getBestCmap()
        if cmap is None:
            raise ValueError(f"Tag icon font has no Unicode cmap: {icon_font_path}")
        glyph_set = icon_font.getGlyphSet()
        for text, name, codepoint in CUSTOM_TAGS:
            if codepoint not in cmap:
                raise ValueError(f"Missing tag icon U+{codepoint:04X} in {icon_font_path}")
            outline = pathops.Path()
            glyph_set[cmap[codepoint]].draw(outline.getPen(glyphSet=glyph_set))
            is_cutout = text in CUTOUT_TAGS
            default_ratio = ICON_SLOT_WIDTH_RATIO if is_cutout else INSET_ICON_WIDTH_RATIO
            width_ratio = ICON_WIDTH_OVERRIDES.get(text, default_ratio)
            icons[name] = (outline, is_cutout, width_ratio)

    for source in designspace.sources:
        font = source.font
        if font is None:
            raise ValueError(f"Tag icons require a UFO font: {source.name}")
        background_glyph = font["base.bg"]
        cell_width = background_glyph.width
        background = pathops.Path()
        background_glyph.draw(background.getPen())
        x_min, y_min, x_max, y_max = background.bounds
        center_x = (x_min + x_max) / 2 - cell_width * ICON_LEFT_SHIFT_RATIO
        center_y = (y_min + y_max) / 2
        top_right = max(x for x, y in background.points if y == y_max)
        bottom_right = max(x for x, y in background.points if y == y_min)
        slant = (top_right - bottom_right) / (y_max - y_min)
        left_cap = font["circle_start.bg"]
        cap_outline = pathops.Path()
        left_cap.draw(cap_outline.getPen(glyphSet=font))
        # Draw the cap over the spacer so the cutout can extend into that cell.
        background = pathops.op(
            cap_outline.transform(translateX=-left_cap.width),
            background,
            pathops.PathOp.UNION,
        )
        window = _inset_window(cell_width)
        for name, (outline, is_cutout, width_ratio) in icons.items():
            left, bottom, right, top = outline.bounds
            scale = cell_width * width_ratio / (right - left)
            icon = outline.transform(
                scaleX=scale,
                scaleY=scale,
                translateX=-(left + right) * scale / 2,
                translateY=-(bottom + top) * scale / 2,
            )
            cutout = (
                icon
                if is_cutout
                else pathops.op(window, icon, pathops.PathOp.DIFFERENCE)
            )
            cutout = cutout.transform(
                skewX=slant, translateX=center_x, translateY=center_y
            )
            glyph = Glyph(name=name, width=cell_width)
            pathops.op(background, cutout, pathops.PathOp.DIFFERENCE).draw(
                glyph.getPen()
            )
            font[name] = glyph
