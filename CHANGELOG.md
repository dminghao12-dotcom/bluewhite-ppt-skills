# 更新记录

## 4.5.0（2026-12-27）

- 新稿先整理逐页材料，再按用途、图表数量、图片宽高比、表格尺寸和文字量比较模板。未提供 `--brief` 或明确页码时，`reports.py start` 先生成用途提纲。旧版按样例顺序起稿的用法改为显式传入 `--example-order`。
- 学者红新增双表与贡献分析、教学荣誉与四张独立照片。学术蓝新增三项发现与图解数据、现场照片与双表。两套共 143 个版式编号，含 90 张原页和 53 张扩展页。
- 首页新增文献汇报、开题答辩和人才竞选，提供 PPTX、PDF、Word 和全部页面预览。两种安装包均可用 `python scripts/reports.py cases all -o out/新稿` 重新生成三份稿。
- 修正原模板箭头和图注遮挡。成稿会再次检查图表位置，核对讲稿、PDF 页数和可编辑工作簿。完整自检覆盖 11 份整稿及两套风格的新数据试跑。

## 4.4.2（2026-12-27）

- 发布学术蓝四份完整报告，组会文献 8 页、开题或中期答辩 8 页、人才竞选 12 页、科研汇报 15 页。学者红四份共 50 页。每份均提供 PPTX、PDF 与逐页 Word 讲稿。
- 首页按学者红、学术蓝展示两张四宫格。每种风格可单独展开四份报告，按页浏览并下载。顶部提供轻量包和高清素材完整包。
- 学术蓝可根据证据关系、图片比例和图表数量选择原模板。支持同源图片局部放大、单页五章目录、读数表旁的分组小图。检查环节增加重复用图、稀疏散点、坐标尺度和文字越界提示。
- 两种技能包可在本地重建八份整稿。`python scripts/check_install.py --full` 会额外从空白清单和独立 CSV 生成两种风格的三图页，检查原生工作簿和讲稿。

## 4.4.0（内部草稿，2026-12-27）

- 学术蓝增加组会文献汇报 10 页、开题或中期答辩 11 页、人才竞选 17 页和科研汇报 15 页。学者红保留原有的四份整稿。
- 首页每种风格用一张四宫格展示四类内页。点报告标题可按顺序查看整份缩略图，下载 PPTX、PDF 和逐页 Word 讲稿。
- 轻量包与完整包均能离线生成八份整稿。两种风格都支持根据用途新建空白清单，学术蓝人才竞选保留五个章节各自的目录高亮。

## 4.3.0（2026-12-27）

- 学者红提供四份完整报告，组会文献汇报 10 页、开题或中期答辩 11 页、人才竞选 17 页、科研汇报 12 页。首页按顺序展示每一页，可下载 PPTX、PDF 和逐页讲稿。
- 轻量包与完整包均包含四套制稿清单、预览图和全部所需素材。新增 `reports.py demo` 复现整稿，`reports.py start` 为自己的材料生成空白清单和图文指引。
- 安装自检支持四份学者红稿和学术蓝示例。新增中文路径、独立安装环境、表格和图表数据替换检查。

## 4.2.0（2026-12-27）

- 科研技能保留学者红和学术蓝，分别推荐 46 和 85 种版式。学者红的扩展页沿用原模板的分组、标题、表格、图框与红签。
- 学者红先确认汇报场合。组会文献汇报、开题或中期答辩、人才竞选和科研汇报分别提供组织建议及可编辑样页。
- 依据材料与时长决定篇幅。一页一个主要观点，必要时在页底突出结论。保留原模板页眉。
- 精简安装包，移除独立组会蓝、结题蓝和离线选择器。工作汇报技能保持原样。

## [3.3.2](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/tag/v3.3.2)（2026-12-22）

- [首页](README.md) 提供科研与工作汇报的独立下载、两段可复制的提示词和无需自备材料的试用示例。四份科研样稿与 15 页工作汇报继续完整展示。
- [科研轻量包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.2/research-ppt-skill-lite-v3.3.2.zip) 从约 6.1 MB 降至 3.6 MB，保留四种风格和 169 个版式。[科研完整包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.2/research-ppt-skill-v3.3.2.zip) 另含高分辨率模板和四套样稿的生成材料。
- 两个包均移除离线版式选择器。制稿后的逐页对照使用本次渲染器生成实际用到的模板页，同一页重复引用时只渲染一次。原有清单和指定模板页号的用法仍可使用。
- [工作汇报包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.2/blue-report-ppt.zip) 补全 12 页试做示例的命令与配置，缩短示例文案并补齐未替换的标题。页库和制稿脚本不变。

## [3.3.1](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/tag/v3.3.1)（2026-12-20）

- 默认下载 [轻量包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/research-ppt-skill-lite-v3.3.1.zip)，约 6.1 MB。合并两份选择器，压缩模板背景、示例图片及 229 张版式与样稿预览。使用者插入的图片保持原文件质量。[完整包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/research-ppt-skill-v3.3.1.zip) 保留高清预览与整稿复现素材。
- 两种包都内置结题蓝 20 页、学者红 17 页、组会蓝 59 页和学术蓝 73 页。新增三套保留版式、图框和字体，移除示例人物、证书、校徽和编辑记录。
- [四套样稿](README.md#科研汇报) 共 60 页，覆盖光伏储能、月球撞击坑、自注意力和住宅降温。每套可下载 PPTX、PDF 和 Word 讲稿，附生成清单、图件和数据。离线选择器支持翻页、选单页、导出整套页序和同题对比。
- 新增按信息量选页、31 个可编辑数据图位、表格高亮和合并单元格检查。修正分组页题、讲稿计时、整数轴、双图边距和表格遮挡。
- 加入 [安装自检](research-ppt-skill/INSTALL.md)，支持逐套重建和渲染。改进重名文件保护、输入错误提示和渲染失败后的备用转换。学术蓝旧清单和工作汇报技能继续可用。

## [3.2.0](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/tag/v3.2.0)（2026-12-16）

- 在 7 种原版式的 11 个图位支持可编辑数值曲线、散点和分类柱图。读取 CSV、XLSX、已有 PPTX 中的图表缓存或内联数据。局部图直接引用同页主图，保留采样点和缺测。
- 增加 [室温教学示例](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.2.0/research-charts.pptx) 和 [科研数据图表说明](research-ppt-skill/references/research-plots.md)。离线选择器支持按可用数据图位筛选。
- `finish.py` 统一生成、渲染和原页对照。可用 `review_deck.py` 检查没有生成清单的旧稿，提示重复底栏、图位偏移、工作簿缺失及当前 PDF 中的刻度和文字遮挡。
- 工作汇报、原模板及既有学术蓝清单格式保持兼容。

## [3.1.0](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/tag/v3.1.0)（2026-12-13）

- 科研类合并为一个 `research-ppt-skill`。无须选择汇报类型或固定页序，按每页实际内容、图位和文字量选版。工作汇报保持原样。
- [完整技能包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.1.0/research-ppt-skill-v3.1.0.zip) 内置 73 页原模板和可双击打开的离线版式选择器。支持按图数、关键词检索和跨页组合。
- 取消旧版三个独立的预设页序。历史内容清单仍按页号读取。旧 JS 和项目生成脚本收在 [legacy](legacy/README.md)，不再注册为额外技能。

## [3.0.1](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/tag/v3.0.1)（2026-12-13）

- 源码仓库和 [完整科研包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.0.1/research-ppt-skill-v3.0.1.zip) 现已包含 73 页 [学术蓝原模板](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.0.1/academic-blue-73.pptx)，三个科研场景均可直接选页。工作汇报沿用原版。
- 快速开始直接生成首页的 8 页答辩样稿。打包时核对原件指纹，并在独立目录验证解压后的技能与示例。

## [3.0.0](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/tag/v3.0.0)（2026-12-13）

- 科研汇报、论文精读和项目答辩合并到 `research-ppt-skill`，三个场景均按用户提供的 73 页原稿选页。已有脚本及调用名称保留用于兼容。
- 新增版式索引、离线选页、内容清单、原生对象填充、模板对照检查、逐页讲稿与本地打包。图表和工作簿按页独立，支持复用同一页和替换组内图片。
- 提供 7 页经典信息图试用稿的源文件。此版本的用户可从 3.0.1 补下载 73 页模板。
- 工作汇报 `blue-report-ppt` 保持 2.3 时的文件、接口和示例。

## 2.3（2026-12-09）

**全面提升跨模型、跨 Agent 与跨平台稳定性**
- **仓库通用**：新增零依赖环境体检脚本 `check_env.py`（检查依赖、渲染引擎与中文字体并输出四套就绪总览）；总说明新增「做出示例效果的 3 个关键」与选型建议。
- **`bluewhite-paper-review-deck`**：`SKILL.md` 瘦身 82%（移除文档内重复粘贴的上千行源码，改为直接引用 `bluedeck/`），清理内部工具名词；`paperfig.py` 支持跨平台临时目录与 `PyMuPDF` 自动兜底（Windows 无 poppler 也可裁论文原图，并新增 `cover` 命令与宽泛图注识别）；新增自动体检脚本 `bluedeck/audit.py`；放宽配图通道分级策略。
- **`blue-report-ppt`**：`SKILL.md` 改为精简中文并置顶五条防呆铁律；`tpl.py check` 升级为自动比对原始模板库，可揪出所有未替换的原模板文案并拦截非法反斜杠与残余分隔符；`tpl.py` 新增跨平台 `render` 命令（Windows 自动退回 PowerPoint / WPS COM）。
- **`dachuang-ppt`**：`SKILL.md` 瘦身 78%（历史专项细则拆入 `references/advanced-cases.md`）；新增独立跨平台渲染脚本 `scripts/render.py`（Windows 无 LibreOffice 自动退回 PowerPoint / WPS COM）；放宽配图降级策略，扩展模板自动搜索路径。
- **`research-ppt-skill`**：新增 7 页最小合规起步样板 `assets/starter-minimal.json`（生成 / lint / `spec_audit` 零错零警全部通过）；`SKILL.md` 置顶 10 条硬铁律并放宽生图通道分级规则；`scripts/render.py` 补齐 Windows COM 导出 PDF 与动态长宽比。

## 2.2.1（2026-12-09）

- **blue-report-ppt**：修复 Windows 下因反斜杠路径导致 `.rels` 被误删以及重复页 / 跨页拼装 / 复制图表写入非法路径的问题，`check` 新增反斜杠校验；`tpl.py` 新增 `render` 子命令，支持 LibreOffice + poppler（或 PyMuPDF），并在 Windows 无 LibreOffice 时自动回退到 PowerPoint / WPS COM 导出 PDF 与逐页预览图。
- **bluewhite-paper-review-deck**：`render.sh` 在无 LibreOffice / poppler 时新增 Windows PowerPoint / WPS COM 兜底渲染（`render_wps.py`），同步更新 `SKILL.md` 真源与 `README.md`，并补齐页码补零、Python 命令探测与非 Windows 提示优化。

## 2.2（2026-12-01）

- 新增 `blue-report-ppt` 工作汇报技能。通用版内置 36 页蓝色看板模板，支持整页复用、跨页拼接，以及替换文字、原生图表数据和演讲备注。
- README 按「科研汇报（3 套）」和「工作汇报（1 套）」组织，补充工作汇报样稿预览、安装依赖和使用示例。

## 2.1（2026-12-01）

**新增 `bluewhite-paper-review-deck`（开源蓝白文献汇报技能）**
- 面向开放获取论文的组会文献汇报（Journal Club），支持单篇深读（默认，8–16 页）与多篇各自独立精读。
- 内置 12 套默认学术版式：基础 6 套（`cover / toc / divider / brief / closeread / ending`）+ 新增 6 套默认内容版式（`bgCompare / stepsFig / dualFig / ctrlFig / modelFlow / review`），并写入相邻页面轮换规则。
- 细节优化：分点默认统一使用 `➢` 箭头；富文本新增 `<<斜体>>` 支持；所有带图版式统一支持一句话 `note`（读图提示）。
- 修复原包 `make_hermes_md.py` 换行符语法错误及 `closeread` 无 `note` 时图片框高度溢出问题；同步更新 14 页全版式自检与 README 预览图。

## 2.0（2026-11-10）

**通用**
- 去掉 Hermes 专属写法：`~/.venvs/ppt`、`~/.hermes/skills/...`、`~/Documents/Hermes成果`、`clarify` / `write_file` / `web_extract` / `MEDIA:` 等全部改成 `$PY` / `$S` / 通用描述；两份 SKILL.md 开头新增「运行约定」，说明提问、看图、生图通道、交付文件在不同 agent 下怎么做，以及配套技能缺失时的手工做法。
- frontmatter 规范成 `name / description / license / metadata`，description 写清触发场景与分流。
- 两个技能各补一份 `INSTALL.md`（原 README 引用但缺失）。
- **正文默认 18 pt**，已写进代码，不需要额外设置。

**research-ppt-skill**
- SKILL.md 从 605 行 / 159 KB 压到 188 行 / 19 KB；原正文**无删减**迁入 9 份新 references（scenarios、intake-outline、visuals-rules、build-verify-deliver、page-writing、visual-rules、pitfalls、qa-checklist、templates-video-styles），主文件只留骨架、硬规则和“什么时候读哪份”的索引。
- `info_style.py` 新增 `FONT_TIERS`：默认 18 档（正文 18 / 小标题 20 / 说明 16 / 图注 14），`PPT_FONT_TIER=20|21|22|legacy` 换档。时间轴阶段框高度随字号自适应。
- `note(tone="red")` 与 `callout` 不再画红框浅红底（规则早已否掉，代码没跟上），改为浅蓝底细边框 + 红色关键词。
- 补上缺失的 `scripts/add_footer.py`、README 预览图 `docs/`；示例里引用了却从未发布的 4 张流程示意图（`p21–p24.jpg`）改成留空图位，不本机自绘。
- 配图规则改为：GPT 图没拿到就留空图位并在交付回复里列出，流程 / 结构 / 机理示意图本机一律不画。
- 两份示例按 18 档调整措辞与组件：生成日志与 lint 都是 0 错误 0 警告；去掉已停用的 `head_style: "bar"` 与红框强调。
- 修正文档矛盾：自定义模板文档里的“左端竖条”、代码注释推荐红框、踩坑表两行粘连。

**dachuang-ppt**
- `lib.py` 新增字号阶梯 `FS`（12 / 14 / 18 / 19 / 20 / 21 / 26 / 72）；`bullets()` 默认按规则出 ➤ 蓝箭头、1.40 行距、0.30 in 悬挂缩进，支持 `{"label", "text"}` 标签自动大一号。
- `deck-starter` 拷到任意目录都能跑（`DACHUANG_SKILL_DIR` 或常见技能目录自动找模板）；结束页按规则整块重绘，封面单位行删掉重画；页面按 18 pt 重排。
- 默认模板里残留的原项目人名、项目名、单位年份清成占位。
- 写死原项目文字、无法运行的 `build2.py` / `tpluse.py` / `shrink.py` 移到 `examples/project-reference/`，与通用脚本分开。

### 已知限制
- `research-ppt-skill` 的两份示例早于 `spec_audit`，仍有图片尺寸下限、栏首写法等不合规项（原版即如此，本次未整体返工）。它们只当写法参考，新稿以 `page-types.json` 和 `spec_audit` 为准。
- 渲染以 LibreOffice 为准，字体回退时断行与 PowerPoint 略有差别。
