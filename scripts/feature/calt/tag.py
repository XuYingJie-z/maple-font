from __future__ import annotations

from typing import TYPE_CHECKING

from scripts.feature import ast
from scripts.feature.base.clazz import cls_comma, cls_space
from scripts.utils.logging import logger

if TYPE_CHECKING:
    from collections.abc import Sequence

built_in_tag_text = [
    "trace",
    "debug",
    "info",
    "warn",
    "error",
    "fatal",
    "todo",
    "fixme",
    "note",
    "hack",
    "mark",
    "eror",
    "warning",
    "erro",
    "dbug",
    "crit",
    "alert",
    "success",
    "tracing",
    "critical",
]

CUSTOM_TAGS = [
    ("save", "tag_save_icon.bg", 0xF0193),  # nf-md-content_save
    ("debug", "tag_debug_icon.bg", 0xF00E4),  # nf-md-bug
    ("info", "tag_info_icon.bg", 0xF05A),  # nf-fa-circle_info
    ("warn", "tag_warn_icon.bg", 0xEA6C),  # nf-cod-warning
    ("data", "tag_data_icon.bg", 0xF1C0),  # nf-fa-database
    ("figure", "tag_figure_icon.bg", 0xF03E),  # nf-fa-image
]


def tag_upper(text_list: list[str]):
    """
    Create ligature substitution rules for uppercase tag sequences.

    This function takes a list of text strings and generates ligature substitution rules
    for each text, where the text is converted to uppercase and wrapped in square brackets.

    Args:
        text_list (list[str]): A list of strings to be converted into tag ligature rules.

    Returns:
        list: A list of substitution rules where each rule replaces a sequence of
              uppercase characters enclosed in brackets with a corresponding ligature.

    Example:
        >>> tag_upper(['todo'])
        # Generates rule to substitute '[TODO]' with 'tag_todo.liga'
    """
    result = []

    for text in text_list:
        if text not in built_in_tag_text:
            logger.debug("Skip unknown tag ligature: tag=%s", text)
            continue

        source = ["["] + [g.upper() for g in text] + ["]"]
        result.append(
            ast.subst_liga(
                source,
                target=f"tag_{text}.liga",
                lookup_name=f"tag_{text}",
                desc="".join(source),
            )
        )

    return result


def _tag_context_ignores(glyphs: Sequence[str | ast.Clazz], cls_var: ast.Clazz) -> list[ast.Line]:
    first, *rest = glyphs
    return [
        ast.ign(
            ast.cls(
                "(",
                ".",
                "..",
                "...",
                cls_comma,
                ":",
                "::",
                "~",
                ast.gly_seq(">-", "end"),
                ast.gly_seq(">-", "end") + ".cv01",
                "->",
                ast.gly("->", ".cv01"),
                "&",
                ast.gly("&", ".cv01"),
                "$",
                ast.gly("$", ".cv01"),
                "-",
                ast.gly_seq("-", "end"),
                cls_var,
            ),
            first,
            rest,
        ),
        ast.ign(None, first, [*rest, ast.cls(";", ")", ".")]),
        ast.ign([ast.cls(":", "::", ","), cls_space], first, rest),
    ]


def tag_any(text_list: list[str], cls_var: ast.Clazz):
    """
    Generate substitution rules for tags based on a list of text strings.

    This function creates ligature substitution rules for tag-like structures,
    where each text string is converted into a tag format with parentheses.

    Args:
        text_list (list[str]): A list of strings to be converted into tag formats
        cls_var (ast.Clazz): A class variable used for ignoring specific glyph combinations

    Returns:
        list: A list of substitution rules (ast.subst_liga objects) for tag formations

    Example:
        >>> tag_any(['todo', 'fixme'], my_class)
        # Creates substitution rules for 'todo))' -> 'tag_hello.liga'
        # and 'fixme))' -> 'tag_fixme.liga'
    """
    result = []

    for text in text_list:
        if text not in built_in_tag_text:
            logger.debug("Skip unknown tag ligature: tag=%s", text)
            continue

        glyphs = [f"@{g.upper()}" for g in text] + [")", ")"]
        result.append(
            ast.subst_liga(
                glyphs,
                target=f"tag_{text}.liga",
                lookup_name=f"tag_{text}_alt",
                desc=f"{text}))",
                extra_rules=_tag_context_ignores(glyphs, cls_var),
            )
        )

    return result


__map = {
    "<": "sharp_start",
    ">": "sharp_end",
    "(": "circle_start",
    ")": "circle_end",
    "[": "block_start",
    "]": "block_end",
}


def _validate_custom_tag(source: str, target: str, icon_count: int) -> None:
    if len(target) + icon_count != len(source):
        raise ValueError(f"Custom tag {source!r} must have one output glyph per input character.")
    if not target or target[-1] not in __map:
        raise ValueError(
            f"Last letter of `target` must in {list(__map.keys())}, current is '{target[-1:]}'"
        )


def _custom_tag_target(target: str, bg_cls_dict: dict[str, ast.Clazz]) -> list[str | ast.Clazz]:
    target_list: list[str | ast.Clazz] = []
    for target_glyph in target:
        if target_glyph in __map:
            target_list.append(f"{__map[target_glyph]}.bg")
        elif target_glyph.isalpha():
            upper = target_glyph.upper()
            target_list.append(bg_cls_dict.get(upper, f"{upper}.bg"))
        else:
            raise ValueError(
                "All tag content must be in ASCII letters or "
                f"{list(__map.keys())}, current is {target[1:-1]}"
            )
    return target_list


def _custom_tag_rules(source_list: list[str], target_list: list[str | ast.Clazz]) -> list[ast.Line]:
    substitutions: list[ast.Line] = []
    for index in range(len(source_list), 0, -1):
        replacement = target_list[index - 1]
        if isinstance(replacement, ast.Clazz):
            replacement = replacement.glyphs[0]
        substitutions.append(
            ast.subst(
                target_list[: index - 1],
                source_list[index - 1],
                source_list[index:] or None,
                replacement,
            )
        )
    return substitutions


def tag_custom(
    content_list: list[tuple[str, str] | tuple[str, str, str]],
    bg_cls_dict: dict[str, ast.Clazz],
    *,
    cls_var: ast.Clazz | None = None,
):
    """
    Generate custom tag lookup.
    Args:
        content_list: A list of tuples containing:
            - source: Case-sensitive string sequence to match
            - target: ASCII letters and shape delimiters, ending in a delimiter
            - optional icon glyph: One extra cell that also draws the rounded opening cap

        bg_cls_dict (dict[str, ast.Clazz]): Dictionary mapping uppercase letters to background
            class definitions
        cls_var: If supplied, apply context exclusions to bracket-suffixed triggers.
    Returns:
        A list of lookups containing the custom substitutions.
    Example:
        >>> tag_custom([("_TODO_", "(TODO)")], bg_cls_dict)
    """
    result = []
    for source, target, *icon_glyphs in content_list:
        source_list = [ast.gly(glyph) for glyph in source]
        lookup_name = f"custom_tag_{'_'.join(source_list)}"
        exclusions = []
        if cls_var is not None and source.endswith("]]"):
            first, *rest = source_list
            exclusions = [
                *_tag_context_ignores(source_list, cls_var),
                ast.ign("[", first, rest),
                ast.ign(["[", cls_space], first, rest),
                ast.ign(None, first, [*rest, "]"]),
            ]

        _validate_custom_tag(source, target, len(icon_glyphs))
        target_list = _custom_tag_target(target, bg_cls_dict)
        if icon_glyphs:
            target_list[:1] = [ast.SPC, *icon_glyphs]
        result.append(
            ast.Lookup(
                name=lookup_name,
                desc=source,
                content=exclusions + _custom_tag_rules(source_list, target_list),
            )
        )

    return result


def tag_suffix_colon(text_list: list[str]):
    result = []
    for text in text_list:
        text = text.lower()
        if text not in built_in_tag_text:
            raise Exception(
                f"tag with suffix `:` must be in {built_in_tag_text}, but '{text}' is not"
            )

        result.append(
            ast.subst_liga(
                source=f"{text.upper()}:",
                target=f"tag_{text}.liga",
                lookup_name=f"{text}_colon",
            )
        )
    return result


def get_lookup(cls_var: ast.Clazz):
    # Dict to map letter and class.
    # Only letter that has uppercase variant will be added.
    # {"q": ast.Clazz("BgQ", ["Q", "Q.cv01"])}
    bg_cls_dict = {}
    for item in cls_var.glyphs:
        if not isinstance(item, ast.Clazz):
            continue

        first = item.glyphs[0]
        if not isinstance(first, str) or len(first) > 1 or not first.isalpha():
            continue

        gly_list = [f"{first}.bg"]
        for gly in item.glyphs[1:]:
            if isinstance(gly, str) and gly.startswith(first):
                _, feat = gly.split(".", 1)
                gly_list.append(f"{first}.bg.{feat}")

        if len(gly_list) > 1:
            bg_cls_dict[first] = ast.Clazz(f"Bg{first.capitalize()}", gly_list)

    custom_tags: list[tuple[str, str] | tuple[str, str, str]] = []
    for text, icon_glyph, _ in CUSTOM_TAGS:
        label = f"({text.upper()})"
        custom_tags.extend(((f"{text}]]]", label, icon_glyph), (f"{text}]]", label)))

    return [
        ast.cls_states(*bg_cls_dict.values()),
        tag_upper(built_in_tag_text),
        tag_any(["todo", "fixme"], cls_var),
        tag_custom(custom_tags, bg_cls_dict, cls_var=cls_var),
        # =========================================================
        #                Mark annotation in Xcode
        #             example: `// TODO: code review`
        #   Limitation: the first glyph before will be overlapped
        # ---------------------------------------------------------
        tag_suffix_colon(
            [
                # "todo",
                # "mark",
            ]
        ),
        # =========================================================
    ]
