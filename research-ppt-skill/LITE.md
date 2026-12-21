# 科研 PPT 轻量包

内置组会蓝、学术蓝、结题蓝和学者红，共 169 个版式。直接给材料，助手会按每页内容选版。

## 先做第一份 PPT

解压后，把 `research-ppt-skill` 文件夹和论文 PDF 放在同一目录。用能读写文件、执行命令的 AI 助手打开这个目录，例如 Codex。把这段话发给它。

```text
请先读 research-ppt-skill/SKILL.md，配置依赖。
用我的论文做一份 10 分钟的组会 PPT，重点解释主图和研究局限。
把可编辑的 PPTX 和逐页讲稿放进成稿文件夹。
```

还没准备材料时，可以直接让助手“用包内的 room-curve.json 生成两页室温曲线示例，附讲稿”。需要指定风格时加一句“用组会蓝”即可。

## 命令行试跑

在本目录运行以下命令。生成 PDF 和原页对照需要 LibreOffice，Windows 也可使用 PowerPoint 和 pywin32。没有渲染器时去掉自检命令的 `--render`，给生成命令加 `--no-render`。

```bash
python -m pip install -r requirements.txt
python scripts/check_install.py --render
python scripts/finish.py assets/room-curve.json -o out/demo.pptx --notes
```

打开 `out/demo.pptx` 和 `out/demo.docx`。第一张幻灯片展示整段曲线与局部放大，第二张并列比较三个指标。已渲染时还可查看 `out/demo.pdf` 和 `out/demo-review/compare.html`。再次运行请换一个文件名。

## 样稿与帮助

[浏览并下载四套样稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills#科研汇报) · [风格与组件](references/style-guide.md) · [图表说明](references/research-plots.md) · [素材来源](references/sample-sources.md) · [安装排错](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/blob/v3.3.2/research-ppt-skill/INSTALL.md)

轻量包压缩了模板背景和示例图片，你插入的图片保留原文件质量。演示前请在目标设备核对微软雅黑、思源宋体和思源黑体的显示与折行。需要完整样稿的数据、配图或 `check_install.py --full` 时，另行解压 [完整包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.2/research-ppt-skill-v3.3.2.zip)。两个版本的脚本和模板请分开存放。
