# -*- coding: utf-8 -*-
"""greenhouse：小学科学「温室效应与低碳生活」知识工具。

内置温室效应成因链（太阳辐射→地表升温→红外辐射→温室气体吸收→热量滞留）、
主要温室气体（二氧化碳、甲烷、水蒸气、一氧化二氮，各含来源与作用）、全球
变暖的主要影响，以及按 出行/用电/饮食/购物 分类的低碳生活建议；并提供四选
一练习、知识卡、A4 练习纸与温室效应示意图（SVG）。
"""

from .knowledge import (
    ACTIONS,
    CATEGORIES,
    CAUSE_STEPS,
    CATEGORY_NAMES,
    GASES,
    GAS_NAMES,
    IMPACTS,
    Gas,
    Question,
    QuizItem,
    actions_for,
    find_gas,
    make_questions,
    make_quiz,
    normalize_category,
    normalize_gas,
)
from .render import render_cards, render_demo, render_sheet

__version__ = "0.1.0"

__all__ = [
    "CAUSE_STEPS",
    "GASES",
    "GAS_NAMES",
    "IMPACTS",
    "ACTIONS",
    "CATEGORIES",
    "CATEGORY_NAMES",
    "Gas",
    "QuizItem",
    "Question",
    "normalize_gas",
    "normalize_category",
    "find_gas",
    "actions_for",
    "make_quiz",
    "make_questions",
    "render_cards",
    "render_sheet",
    "render_demo",
    "__version__",
]
