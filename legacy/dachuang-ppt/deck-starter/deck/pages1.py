# -*- coding: utf-8 -*-
"""自绘页（沿用 lib 的版式组件），不依赖模板里的形状。

这两个函数是**骨架示例**：把文字换成你项目的就行，版式不用重排。
"""
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

from .lib import (BLUE, BLUE_D, BLUE_L, BLUE_PALE, RED, BORDER, BG_SOFT, TXT, GRAY,
                  WHITE, FS, textbox, para, shape, card, bullets, conclude, caption,
                  chip, arrow_right, header, judgment, rich, placeholder)


# ------------------------------------------------------------------ 2.1 背景与问题
def s03(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    header(s, '2.1', '研究背景与问题')
    judgment(s, '【工程需求明确】，但现有方法在【精度】与【成本】上难以兼顾')

    xs = [0.42, 4.62, 8.82]
    titles = ['行业背景', '现有方法', '关键缺口']
    items = [
        ['需求侧增速快，年增约 8%', '政策与考核压力同步加码', '标定成本占运维投入较高'],
        ['机理模型精度高但标定慢', '数据驱动模型依赖大样本', '两类方法难以兼顾成本'],
        ['小样本工况下误差偏高', '跨场景迁移能力不足', '缺少统一的误差评价口径'],
    ]
    for x, t, its in zip(xs, titles, items):
        card(s, x, 1.72, 4.10, 2.75, ribbon=t)
        box = textbox(s, x + 0.22, 2.40, 3.66, 1.95)
        bullets(box.text_frame, its, hang=0.24)

    # 下半区：一条“缺口 → 目标”的因果条
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.42, 4.78, 12.48, 1.20,
          fill=BG_SOFT, line=BORDER, line_w=0.75, radius=0.06)
    box = textbox(s, 0.62, 4.84, 12.08, 1.08, anchor=MSO_ANCHOR.MIDDLE)
    para(box.text_frame, [('缺口：', RED, True),
                          ('小样本 + 跨场景下模型不易迁移', TXT, False),
                          ('   →   目标：', BLUE, True),
                          ('在样本量减少 50% 的条件下，误差不高于基线', TXT, False)],
         first=True, space_after=0, line=1.2)

    conclude(s, '本项目从【迁移学习】切入，把标定成本压到原来的三成以内')


# ------------------------------------------------------------------ 3.1 技术路线
def s05(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    header(s, '3.1', '技术路线')
    judgment(s, '四步主线：【数据治理】→【模型构建】→【迁移适配】→【现场验证】')

    # 左：标准 16:9 大图占位（7.20×4.05 in），留给用户自行生图替换，不用代码色块硬拼
    placeholder(s, 0.44, 1.74, 7.20, 4.05, '技术路线总图',
                '内容：数据治理 → 模型构建 → 迁移适配 → 现场验证（附反馈校正）\n留给用户按 16:9 生图后直接替换',
                aspect='16:9')
    caption(s, 0.44, 5.84, 7.20, '图 1  项目总体技术路线示意（待生图替换）')

    # 右上：三阶段核心产出
    card(s, 7.88, 1.74, 5.02, 2.72, ribbon='阶段交付物')
    box = textbox(s, 8.08, 2.38, 4.64, 1.98)
    bullets(box.text_frame, [
        {'label': '数据治理', 'text': '对齐口径并交付标准化数据集'},
        {'label': '模型构建', 'text': '基线误差较现有方法下降 15%'},
        {'label': '迁移适配', 'text': '交付权重配置，支持快速上线'},
    ], size=16, hang=0.24, space_after=6, line=1.35)

    # 右下：关键里程碑
    card(s, 7.88, 4.62, 5.02, 1.62, ribbon='关键时间节点')
    box = textbox(s, 8.08, 5.20, 4.64, 0.96)
    para(box.text_frame, [('第 1–4 月  ', BLUE, True), ('完成数据治理与方法确定', TXT, False)],
         size=15, first=True, space_after=3, line=1.15)
    para(box.text_frame, [('第 5–8 月  ', BLUE, True), ('模型开发与小样本内测', TXT, False)],
         size=15, space_after=3, line=1.15)
    para(box.text_frame, [('第 9–12 月 ', BLUE, True), ('现场验证与结题验收', TXT, False)],
         size=15, space_after=0, line=1.15)

    conclude(s, '路线按【月度节点】推进，任一步延误都能在双周例会暴露')
