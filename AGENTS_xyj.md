# Maple Mono V8 customization handoff

Use the repository's [AGENTS.md](AGENTS.md) for shared workflows and [README_xyj.md](README_xyj.md) for the owner's build and installation notes. The local branch is `maple_xyj`, based on upstream `variable` commit `f4c57807eb855b847b37ecfaa57cc9f73bef7b70`. Treat the upstream remote as read-only.

## Custom tags

The triggers are lowercase and match an exact number of closing brackets. Both forms use the same rounded Maple Mono background. The third bracket provides one cell for the icon before the uppercase text.

| Text | Text only | With icon | Nerd Fonts 3.5.0 icon |
| --- | --- | --- | --- |
| SAVE | `save]]` | `save]]]` | `nf-md-content_save` `U+F0193` |
| DEBUG | `debug]]` | `debug]]]` | `nf-md-bug` `U+F00E4` |
| INFO | `info]]` | `info]]]` | `nf-fa-circle_info` `U+F05A` |
| WARN | `warn]]` | `warn]]]` | `nf-cod-warning` `U+EA6C` |
| DATA | `data]]` | `data]]]` | `nf-fa-database` `U+F1C0` |
| FIGURE | `figure]]` | `figure]]]` | `nf-fa-image` `U+F03E` |

Edit `CUSTOM_TAGS` in [tag.py](scripts/feature/calt/tag.py) to change the stems, internal glyph names, or icon codepoints. It generates both `calt` lookups from each entry, with the longer trigger first. Keep the exclusions for extra brackets, identifier and member prefixes, and opening brackets used in nested indexing. The substitutions use unencoded glyphs and preserve the Unicode input and total advance.

The six old custom `))` triggers now shape as ordinary text. The upstream `todo))`, `fixme))`, and bracketed tags use separate lookups.

## Icon outlines

The codepoints in `CUSTOM_TAGS` select donor outlines from the tracked Nerd Font Mono base `sources/MapleMono-NF-Base-Mono.ttf`. [tag_icons.py](scripts/feature/tag_icons.py) draws the cutout, cell background, and left cap as one glyph. The leading `SPC` reserves the cap's advance.

- `CUTOUT_TAGS` contains `data`, `debug`, `figure`, `info`, and `save`. This mode subtracts the icon from the tag background, revealing the terminal background through the icon.
- WARN uses a rounded inset. The inset exposes the terminal background, with the original icon filled in the same foreground color as the surrounding tag.
- `ICON_SLOT_WIDTH_RATIO = 1.0` sets the inset width and default cutout width. `INSET_ICON_WIDTH_RATIO = 0.94` sets the foreground icon width inside the inset. `ICON_WIDTH_OVERRIDES` sets INFO to 1.10 times the cell width. Each icon glyph advances by one full cell.
- `ICON_LEFT_SHIFT_RATIO = 0.10` moves the icon and inset toward the left cap. They follow the shear of the master’s background in italic.

The Fontmake preparation stage adds the icon glyphs before compiling the feature source. The Designspace generation task uses the same helper. [The base-font cache fingerprint](scripts/pipeline/artifacts.py) includes the icon donor and the tag Python files, so an outline-only edit invalidates the cached base fonts.

## Local build profile

- Use Maple Mono at the default 600-unit Latin advance and line height `1.0`.
- Keep `ligature` enabled, `remove_tag_liga` false, and `infinite_arrow` false. The local feature freeze enables `cv01`, `cv02`, `cv31`, `cv61`, and `cv67`, and disables `cv46`.
- The standard static Nerd Font profile uses a hinted base. For Simplified Chinese, `cjk.locales.cn` and `cjk.narrow` are true, and `cjk.variable` and `cjk.use_hinted` are false. [base.py](scripts/config/base.py) sets `glyph_width_cn_narrow` to 1100 units. The narrow CJK merge marks the combined font as proportional while the Latin tag cells keep their 600-unit advance.
- The local CJK asset is `cn-base-static.zip` at the repository root. See the asset setup in [README_xyj.md](README_xyj.md).

Use the existing Python 3.12 uv environment. Run both commands from the repository root.

```bash
uv run --no-sync python build.py --dry --format ttf
uv run --no-sync python build.py --format ttf
```

The owner's main test faces are `fonts/NF-CN/MapleMono-NF-CN-Light.ttf` and `fonts/NF-CN/MapleMono-NF-CN-LightItalic.ttf`. For a build restricted to Light and Light Italic, include Regular for the hinting reference. The `--least-styles` preset selects Regular, Bold, Italic, and Bold Italic.

## Regeneration and handoff checks

On `maple_xyj`, follow the local validation rules in this section in place of the general validation requirements in `AGENTS.md`. Use the existing uv environment with `uv run --no-sync` and run checks relevant to the change. Type checking is optional.

For icon-only changes, verify the donor codepoints, generate the icon glyphs in the upright and italic masters, and check the generated `calt` lookups.

When trigger rules or glyph names change, regenerate the four `regular`, `italic`, `regular_cn`, and `italic_cn` files under [sources/features](sources/features) and update the relevant feature docs. Run `task.py fea` from a staging workspace under `../tmp/$CODEX_THREAD_ID/`. It resets all `feature_freeze` entries in the working copy of `config.json` to `ignore`. Copy back the required generated feature and documentation updates, keeping the local build settings.

For a quick shaping check, use `save]]` and `save]]]` with `calt` enabled. At the default width they should occupy six and seven cells. Use `SAVE]]`, `save))`, `save]]]]`, `obj.save]]]`, and `a[b[save]]` as ordinary-text controls. Also check `todo))`, `fixme))`, and `=>` for upstream behavior. The inset version passed HarfBuzz checks for all twelve triggers and fixed advances in the NF-CN Light and Light Italic test builds. Use the target terminal to judge the icon and inset at the owner's usual font size.
