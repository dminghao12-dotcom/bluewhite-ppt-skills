# 科研 PPT 轻量包

包含结题蓝、学者红、组会蓝和学术蓝四套模板。双击 `四种风格版式选择器.html`，可离线查看 169 个版式和四份样稿的 60 张缩略图，支持单页挑选、导出页序和同题对比。

把解压得到的 `research-ppt-skill` 文件夹和材料交给能运行命令的助手。可以直接说“请读 SKILL.md，用组会蓝讲解附件里的论文，附逐页讲稿”。按材料替换示例图文时，自己的原始图片不会经过轻量包的压缩程序。

## 安装与验证

在本目录运行以下命令。需要预览时安装 LibreOffice，Windows 也可使用已安装的 PowerPoint 和 pywin32。只检查结构可去掉自检命令的 `--render`，并给生成命令加 `--no-render`。

```bash
python -m pip install -r requirements.txt
python scripts/check_install.py --render
python scripts/finish.py assets/room-journal.json -o out/journal.pptx --notes
```

输出在 `out`，同名文件不会覆盖。演示前请在目标设备上核对微软雅黑、思源宋体和思源黑体的显示与折行。模板文件已经压缩，请保留原目录和文件名。

## 可选资料

[下载成稿、PDF 和逐页讲稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/tag/v3.3.1) · [风格与组件](references/style-guide.md) · [图表说明](references/research-plots.md) · [素材来源](references/sample-sources.md)

轻量包适合日常制稿。内置背景、示例图片和预览经过压缩，原生文字、表格和图表可编辑。需要高清原页、复现四套整稿或运行 `check_install.py --full` 时，另解压 [完整包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/research-ppt-skill-v3.3.1.zip)，或使用完整仓库。请勿将两个版本的模板和脚本混装。
