# 科研 PPT 技能 v4.2.0

用 Codex 打开解压后的目录，说“请安装当前目录里的科研 PPT 技能，配好依赖，用学者红和学术蓝各试做一份样稿”。保留既有安装中的个人修改。若当前目录已指向这份源码，直接检查即可。

## 使用

附上论文、实验记录或项目材料，说明汇报时长。学者红会先确认是组会文献汇报、开题或中期答辩、人才竞选，还是科研汇报。用途说清后直接按场合组织内容。学术蓝可按材料直接选页。

[四类汇报的讲法](references/report-types.md) · [新增版式](references/extended-pages.md) · [材料与数据来源](references/sample-sources.md)

## 安装检查

将含有 SKILL.md 的 research-ppt-skill 文件夹放到 Codex 的技能目录。从该文件夹运行下列命令，使用同一 Python 3.9 或更高版本环境。

```bash
python -m pip install -r requirements.txt
python scripts/blueprint.py styles
python scripts/check_install.py
```

应显示学者红和学术蓝均通过。可用 `--full` 同时检查逐页讲稿，用 `--render` 检查本机渲染。优先使用思源黑体 CN、思源宋体 CN Heavy 和微软雅黑。缺字体时，预览的断行和实际 PowerPoint 可能不同。

## 从样页开始

```bash
python scripts/blueprint.py outline
python scripts/blueprint.py outline 组会文献汇报
python scripts/finish.py assets/scholar-cases.json -o out/四类典型页.pptx --notes
python scripts/finish.py assets/scholar-thermal.json -o out/住宅降温.pptx --notes
python scripts/finish.py assets/dual-scholar.json -o out/教室采光红.pptx --notes
python scripts/finish.py assets/dual-academic.json -o out/教室采光蓝.pptx --notes
```

输出请使用新路径。没有渲染器时可在制稿命令末尾加 `--no-render`，只检查结构和数据。遇到模板指纹不符时，从同一版本的安装包恢复文件。轻量包和完整包的模板压缩方式不同，请分别使用。

[填写方法](references/blueprint-input.md) · [图表说明](references/research-plots.md) · [示例与下载](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills#scholar)
