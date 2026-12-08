
## 构建环境

本机已有 Python 3.12.12。首次准备环境时，按仓库的 `uv.lock` 同步构建依赖。

```shell
cd ~/xyj/project/organoid_scRNAseq/combine_data/maple-font
uv sync --locked --no-dev --python 3.12
```

已有 `.venv` 时，在仓库目录准备好 [简体中文基底](#简体中文基底)，再查看 `config.json` 的实际生效设置并构建。

```shell
uv run --no-sync python build.py --dry
uv run --no-sync python build.py --format ttf
```

本地改动用现有 `.venv` 做针对性验证，通过 `uv run --no-sync` 运行。类型检查为可选项。 [本地验证约定](AGENTS_xyj.md#regeneration-and-handoff-checks)

## 简体中文基底

简体中文字形来自文渊圆体简体 1.110。集成中文时需要把官方 `cn-base-static.zip` 放在 `build.py` 同一目录。 [直接下载 ZIP](https://github.com/subframe7536/maple-font/releases/download/cjk-base/cn-base-static.zip) · [官方 CJK 基底发布页](https://github.com/subframe7536/maple-font/releases/tag/cjk-base)


```shell
curl -fL -o cn-base-static.zip \
  https://github.com/subframe7536/maple-font/releases/download/cjk-base/cn-base-static.zip
```

中文字体设置

```
cofig 中 cn 改成 true ，variable 不需要改
narrow 设为 true 可以让中文紧凑
"cjk": {
      "variable": false,
      "locales": {
        "cn": true,
      }
      "narrow": true,
}

```


## 我的 V8 设置

| 选项 | 作用 | 我的选择 |
| --- | --- | --- |
| 字体族名 `family_name` | 在应用里选择基础字体时使用的名称。 | `Maple Mono` |
| 字宽 `width` | 控制每个等宽字符格的宽度。 | `default`（600 字体单位） |
| 行高 `line_height` | 调整默认行高的比例。 | `1.0` |
| Nerd Font `nerd_font.enable` | 生成带终端图标的 `Maple Mono NF`。 | 开启，使用普通静态 NF |
| Hinting `use_hinted` | 为 Nerd Font 使用带像素对齐提示的 TTF 底本，帮助小字号显示。 | 开启 |
| CJK `cjk.locales` | 把所选的中文、日文或韩文字形合入字体。 | 启用简中（`cjk.locales.cn: true`），生成静态版（`cjk.variable: false`） |
| 普通连字 `ligature` | 将 `->`、`=>` 等符号组合显示为连字。 | 开启 |
| 标签连字 `remove_tag_liga` | 控制 `todo))`、`fixme))` 等文本标签。 | 开启（`remove_tag_liga` 为 `false`） |
| 无限箭头 `infinite_arrow` | 让箭杆随连续的 `-` 或 `=` 延伸。 | 关闭 |
| `cv01` | 将 `@`、`$`、`&`、`%`、`Q` 和部分箭头换成较常见的造型。 | 开启 |
| `cv02` | 使用带上臂的正体小写 `a`。 | 开启 |
| `cv31` | 使用带上臂的斜体小写 `a`。 | 开启 |
| `cv61` | 让逗号和分号使用直尾字形。 | 开启 |
| `cv67` | 拉高竖线 `\|`，也为相关连字提供较高的竖线字形。 | 开启 |
| `cv46` | 给斜体小写 `l` 加一个向左的底横。 | 关闭（`disable`） |
| 自定义标签 | 显示纯文字或带图标的圆角标签。 | [六组小写触发词](#自定义标签) |

## 自定义标签

启用 OpenType `calt` 且 `remove_tag_liga` 为 `false` 时，下表中的输入会显示为圆角标签。

| 显示文字 | 纯文字触发 | 带图标触发 | 图标 |
| --- | --- | --- | --- |
| `SAVE` | `save]]` | `save]]]` | `nf-md-content_save` (`U+F0193`) |
| `DEBUG` | `debug]]` | `debug]]]` | `nf-md-bug` (`U+F00E4`) |
| `INFO` | `info]]` | `info]]]` | `nf-fa-circle_info` (`U+F05A`) |
| `WARN` | `warn]]` | `warn]]]` | `nf-cod-warning` (`U+EA6C`) |
| `DATA` | `data]]` | `data]]]` | `nf-fa-database` (`U+F1C0`) |
| `FIGURE` | `figure]]` | `figure]]]` | `nf-fa-image` (`U+F03E`) |

自定义触发词区分大小写，并匹配准确的括号数量。`SAVE]]`、`SaVe]]]`、`autosave]]`、`obj.save]]]`、`a[b[save]]` 和 `save]]]]` 按普通文本显示。

GSUB 保留原始输入和总字宽。`warn]]` 占六格，`warn]]]` 占七格，图标在圆角底内占一格。触发词和图标集中定义在 `CUSTOM_TAGS`。 [标签源码](scripts/feature/calt/tag.py)

## Light 字重

上面的构建命令会生成完整字重。Light 和 Light Italic 的字重均为 `300`，构建后可从对应目录取用。

| 类型 | Light | Light Italic |
| --- | --- | --- |
| Nerd Font 简中 | `fonts/NF-CN/MapleMono-NF-CN-Light.ttf` | `fonts/NF-CN/MapleMono-NF-CN-LightItalic.ttf` |
| Nerd Font | `fonts/NF/MapleMono-NF-Light.ttf` | `fonts/NF/MapleMono-NF-LightItalic.ttf` |
| 普通 TTF | `fonts/TTF/MapleMono-Light.ttf` | `fonts/TTF/MapleMono-LightItalic.ttf` |

在支持选字重的应用里选 `Light`。如果应用只列字体族，可按版本选择 `Maple Mono NF CN Light`、`Maple Mono NF Light` 或 `Maple Mono Light`。

## 网页快速测试

1. 把自己构建的 TTF 拖入 TestMyFonts，并开启 `calt`。 [TestMyFonts](https://testmyfonts.com/)
2. 输入 `save]]` 和 `save]]]`，检查两种圆角标签。再输入 `SAVE]]`、`a[b[save]]` 和 `save]]]]`，确认仍按普通文本显示。
3. 输入 `->`、`todo))` 和 `[SUCCESS]`，检查编程连字和原生标签。

测试可变字体时，可以分别在正体和斜体里切换 `wght`，检查标签的替换和字宽。

对照原生效果时，可以使用 V8.0 Beta.4 可变字体包里的 `MapleMono[wght].ttf`（正体）和 `MapleMono-Italic[wght].ttf`（斜体）。 [官方发布页](https://github.com/subframe7536/maple-font/releases/tag/v8.0-beta.4)

挑选构建选项时可查 V8 的特性表。例如 `cv69` 单独改变 `@`，`cv46` 改变斜体 `l`。 [V8 OpenType 特性表](documentation/opentype-features.md)
