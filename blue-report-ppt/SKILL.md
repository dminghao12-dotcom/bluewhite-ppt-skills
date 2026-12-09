---
name: blue-report-ppt
description: Builds Chinese work-report decks (述职报告、试用期/年终/年中总结、晋升述职、工作汇报、季度复盘、年度规划) in the 蓝色数据看板 style from a built-in 36-page library, or re-lays out an existing deck into that style. Picks whole pages, composes new pages from blocks of different pages, then rewrites text, native chart data and speaker notes. Use for 述职PPT、工作汇报PPT、年终总结PPT、蓝色汇报风格、按这个风格重排PPT.
---

# 蓝色数据看板式述职汇报 PPT

Build every deck from the built-in page library. Reuse its real shapes, icons, embedded fonts and native charts; only replace text, chart data and notes. Never redraw these components with code (pptxgenjs, python-pptx shapes, HTML…): the library is the design.

`SKILL_DIR` = the folder containing this file.
- `assets/library.pptx`: 36 curated pages (L01–L36), deduplicated from a 136-page template.
- `assets/overview-1..3.jpg`: contact sheets of all 36 pages, labelled. Look at these first.
- `assets/pages/Lxx.jpg`: one page with a 1-inch grid, for choosing compose regions.
- `references/catalog.md`: per-page purpose, header/page-code paragraph index, charts, and common block regions.
- `scripts/tpl.py`: the only tool. Requires python3 + lxml; openpyxl is optional (`pip install -r requirements.txt`).
- `examples/`: fill / chart / compose JSON from a finished 12-page deck.

Copy `scripts/tpl.py` into your working directory and run it there. Never write into SKILL_DIR.

| command | purpose |
|---|---|
| `pick LIB OUT 1,4,6,…` | new deck from library pages, in order (repeats allowed; charts are duplicated) |
| `dump DECK [N…]` | every paragraph as `page:index  text`, plus chart series/categories/values. Works on any .pptx, including a source deck |
| `fill DECK fill.json` | replace paragraph text; **prints WIDTH WARNINGS** when new text is wider than the slot's original |
| `chart DECK chart.json` | rewrite native chart data and the embedded workbook |
| `blocks DECK N` / `compose DECK LIB spec.json` | list shapes with inch coordinates / copy regions of library pages onto a deck page |
| `notes DECK notes.json` / `notes-out ANY.pptx out.json` | write speaker notes / export a deck's notes |
| `check DECK` | package-structure check + leftover template sample copy |
| `render DECK [OUT_DIR]` | render PDF + per-slide PNGs to `OUT_DIR` (default `preview/`); uses LibreOffice + poppler (or PyMuPDF), and falls back to PowerPoint/WPS COM (`pywin32`) on Windows |

## Style rules
- Royal blue `002AD8` dominates. Sky blue `00B0F0` supports, with `006DEC` in between. Yellow and red are only for highlights and warnings.
- Content pages: header 「述职报告--页标题」 top-left (one paragraph containing `--`) and page code 「章-序」 top-right (1-01, 1-02, 2-01…). Renumber page codes per chapter.
- Dense dashboard copy: big number + small unit, ▲/▼ deltas, 4–6-character labels, 「关键词：内容」 lines.
- Default chapters: 回顾总结 / 亮点呈现 / 复盘不足 / 工作计划 / 其它附加. Rename or drop chapters to fit the content.

## Workflow
1. **Get the content.**
   - New deck: collect facts from the user.
   - Re-layout of an existing deck: `dump source.pptx` for text and `notes-out source.pptx notes_src.json` for speaker notes.

   **Use only facts the user gave.** Never invent figures. Where a big-number slot has no data, use a short verbal marker (车次↓, 信任↑, 4类, 全覆盖) or pick a page type without number slots.
2. **Outline.** One message per page: 封面 → 目录 → 章节页 → content → 结尾.
3. **Choose pages** from the overview sheets and catalog.md:
   - 封面: L01, L03
   - 目录: L04 (5 章), L05 (4 章)
   - 章节: L06
   - 结尾: L02
   - 个人简介: L36
   - data overview: L09, L07, L10, L11, L12, L13, L32
   - results: L18, L17, L16, L19
   - before/after comparison: L15
   - problems: L22 (4 categories), L24, L25, L23
   - plans: L27, L31, L30
   - models: L28, L29, L35
   - schedule: L33, L34

   Prefer the page whose slot count matches the content (4 items → a 4-slot page). Don't repeat a page type back-to-back. Proven sets:
   - 12-page 年度述职: `1,4,6,9,11,12,18,21,25,27,33,2`
   - 18-page 试用期汇报 re-layout: `1,5,6,36,32,17,22,6,15,19,18,6,25,31,30,6,24,2`
4. `python tpl.py pick SKILL_DIR/assets/library.pptx out.pptx <list>`
5. **Compose (optional), before filling.** Use it when no single page fits. Start from any content page, clear its body, and paste blocks:
   `{"6": {"clear": [[0,0.92,13.4,6.6]], "blocks": [{"from": 11, "region": [0.3,0.95,8.7,2.05], "to": [0.34,1.0]}]}}`
   - Units are inches on a 13.333×7.5 canvas, with content at y ≥ 0.95. A shape is copied when its center is inside `region`.
   - Take regions from `assets/pages/Lxx.jpg` and catalog.md, and refine them with `blocks`.
   - Keep scale 1 (fonts don't scale). Leave ≥0.15″ between blocks.
6. **`dump out.pptx`**, then write `fill.json` = `{"<page>": {"<paragraph>": "text"}}`.
   - **Length is the main risk.** New text must not be wider than the original in its slot; count a Chinese character as 2, a Latin character as 1. This matters most for headers, cover titles, 目录 cards, pills, tags and big words.
   - **Headers must not exceed the length of the page's original header.** Some header boxes grow leftward past the slide edge.
   - Body paragraphs may run up to about 1.25× the original. Cut words; never shrink fonts.
   - Keep each paragraph's role: titles stay titles, `A./B.` lines stay lines, the number slot holds the number.
   - `"27||所"` writes number and unit into the slot's two runs (big number + small unit).
   - `""` blanks a paragraph you don't need. Fill every paragraph that holds template copy; `dump` again and list the unfilled ones (only bare numbers like 01/02 may stay).
7. `python tpl.py fill out.pptx fill.json`. Fix every WIDTH WARNING tagged 大字/页眉 by shortening; check the 正文 ones in the render and shorten any that wrap or overflow.
8. `chart out.pptx chart.json` = `{"<page>": [{"chart": 0, "cats": [...], "names": [...], "series": [[...]]}]}`. Keep the original series and category counts; use decimals where the original uses ratios.
9. `notes out.pptx notes.json` = `{"<page>": "speaker notes"}`. For a re-layout, carry over every page's notes from `notes-out`, re-keyed to the new page order. A source 目录 page's note («首先汇报第一部分…») goes on the matching 章节页.
10. **Check.** Run `python tpl.py check out.pptx`. Then render and look at every page:
    `python tpl.py render out.pptx` (exports `preview/out.pdf` and `preview/page-*.png`; falls back to PowerPoint/WPS COM on Windows when LibreOffice is absent).
    Look for wrapped titles, numbers split from units, text sitting on graphics, and empty pills. Fix in fill.json, then re-run `pick → (compose) → fill → chart → notes` from scratch. Every step is idempotent from the library, so keep the JSON files as the source of truth.
11. Deliver the .pptx.

## Known preview artifact
LibreOffice reuses glyph layouts from the vertical text on L04 目录. Characters that also appear there can look scrambled on other pages in the preview (「重点」 overlapping, 「回款」 shown as 「款回」). PowerPoint and WPS render correctly. To confirm, `pick out.pptx chk.pptx <pages without the L04 page>` and render that.

## Rules
- L36 has a placeholder circle instead of a photo. Insert only a photo the user supplies.
- Use the user's placeholders (XXX, XXXX.XX) as-is; don't invent names or dates.
- Keep figures consistent across pages. Don't add color bars or change font sizes. If content doesn't fit, choose another page or compose one.
