# -*- coding: utf-8 -*-
"""greenhouse HTML/SVG 渲染模块：知识卡、A4 练习纸与温室效应示意图。

说明：按规范不使用 xml.etree，全部以字符串拼接 + html.escape 生成 HTML/SVG。
"""

import html
from typing import List, Sequence

from .knowledge import ACTIONS, CAUSE_STEPS, GASES, IMPACTS, Question


_CSS: str = (
    "* { box-sizing: border-box; }\n"
    "body { font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif; margin: 0; "
    "background: #f2f8f2; color: #333; }\n"
    ".page { max-width: 900px; margin: 0 auto; padding: 24px; }\n"
    "h1 { text-align: center; color: #2e7d32; }\n"
    "h2 { color: #2e7d32; border-left: 4px solid #66bb6a; padding-left: 10px; }\n"
    ".banner { background: #e8f5e9; border: 1px solid #a5d6a7; border-radius: 8px; "
    "padding: 10px 14px; margin: 16px 0; color: #1b5e20; line-height: 1.6; }\n"
    ".grid { display: flex; flex-wrap: wrap; gap: 16px; }\n"
    ".card { background: #fff; border-radius: 10px; box-shadow: 0 2px 6px "
    "rgba(0,0,0,.12); width: 270px; padding: 14px; }\n"
    ".card h3 { margin: 0 0 6px; color: #2e7d32; }\n"
    ".badge { display: inline-block; border-radius: 4px; padding: 2px 8px; "
    "font-size: 12px; color: #fff; }\n"
    ".badge-gas { background: #66bb6a; }\n"
    ".badge-action { background: #ffa726; }\n"
    ".card p { margin: 6px 0; font-size: 14px; line-height: 1.6; }\n"
    ".card ul { margin: 6px 0 0 18px; padding: 0; }\n"
    ".card li { font-size: 13px; line-height: 1.7; }\n"
    ".sheet { background: #fff; padding: 24px 28px; }\n"
    ".sheet h1 { margin-top: 0; }\n"
    ".meta { color: #666; margin-bottom: 16px; }\n"
    ".question { margin-bottom: 18px; page-break-inside: avoid; }\n"
    ".q-head { font-weight: bold; }\n"
    ".q-cat { color: #2e7d32; }\n"
    ".q-option { margin: 4px 0 4px 24px; }\n"
    ".answers { page-break-before: always; border-top: 1px dashed #999; "
    "padding-top: 12px; }\n"
    ".answer-item { margin: 4px 0; line-height: 1.6; }\n"
    ".chain { font-size: 16px; text-align: center; color: #1b5e20; "
    "background: #e8f5e9; border-radius: 8px; padding: 10px; margin: 14px 0; }\n"
    "ol.steps li { margin: 6px 0; line-height: 1.8; }\n"
    "svg text { font-family: 'PingFang SC', sans-serif; }\n"
    "@media print { body { background: #fff; } .page { padding: 0; } }\n"
)


def _esc(text: str) -> str:
    """HTML 转义，防止文本中的特殊字符破坏页面结构。"""
    return html.escape(text, quote=True)


def write_file(path: str, content: str) -> None:
    """以 UTF-8 编码写入文件，失败时抛出中文 ValueError。"""
    if not isinstance(path, str) or not path.strip():
        raise ValueError("输出路径不能为空")
    try:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)
    except OSError as exc:
        raise ValueError("写入文件失败：%s（%s）" % (path, exc))


def _page(title: str, body: str) -> str:
    """组装完整 HTML 页面。"""
    return (
        "<!DOCTYPE html>\n<html lang=\"zh-CN\">\n<head>\n"
        "<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        "<title>%s</title>\n<style>%s</style>\n</head>\n<body>\n"
        "<div class=\"page\">\n%s\n</div>\n</body>\n</html>\n"
    ) % (_esc(title), _CSS, body)


def _banner() -> str:
    """温室效应知识提示横幅。"""
    return (
        '<div class="banner">温室效应本身是自然现象，适度的温室效应能让地球保持'
        "适合生命生存的温度；只有人类排放过多温室气体、温室效应过度增强时，"
        "才会导致全球变暖。践行低碳生活，人人都是气候行动者。</div>"
    )


def _gas_cards() -> str:
    """温室气体知识卡（名称、来源与作用）。"""
    cards: List[str] = []
    for item in GASES:
        cards.append(
            '<div class="card">\n<h3>%s</h3>\n'
            '<span class="badge badge-gas">温室气体</span>\n'
            '<p><strong>来源：</strong>%s</p>\n'
            '<p><strong>作用：</strong>%s</p>\n'
            "</div>" % (_esc(item.name), _esc(item.source), _esc(item.role)))
    return "\n".join(cards)


def _action_cards() -> str:
    """低碳行动卡（按类别列出建议）。"""
    cards: List[str] = []
    for category, items in ACTIONS.items():
        lis: List[str] = ["<ul>"]
        for action in items:
            lis.append("<li>%s</li>" % _esc(action))
        lis.append("</ul>")
        cards.append(
            '<div class="card">\n<h3>%s</h3>\n'
            '<span class="badge badge-action">低碳行动</span>\n%s\n</div>'
            % (_esc(category), "\n".join(lis)))
    return "\n".join(cards)


def render_cards() -> str:
    """生成低碳行动卡与温室气体卡混合的 HTML 页面。"""
    parts: List[str] = [
        _banner(),
        "<h2>温室气体卡</h2>",
        '<div class="grid">\n%s\n</div>' % _gas_cards(),
        "<h2>低碳行动卡</h2>",
        '<div class="grid">\n%s\n</div>' % _action_cards(),
    ]
    return _page("温室效应知识卡", "\n".join(parts))


def _question_block(index: int, q: Question) -> str:
    """生成一道练习题的 HTML 块。"""
    lines: List[str] = [
        '<div class="question">',
        '<p class="q-head"><span class="q-no">%d.</span>'
        '<span class="q-cat">【%s】</span>%s</p>' % (
            index, _esc(q.category), _esc(q.question)),
    ]
    for i, opt in enumerate(q.options):
        letter: str = chr(ord("A") + i)
        lines.append('<p class="q-option">%s. %s</p>' % (letter, _esc(opt)))
    lines.append("</div>")
    return "\n".join(lines)


def render_sheet(questions: Sequence[Question], answers: bool) -> str:
    """生成 A4 练习纸 HTML，answers 为 True 时附带答案页。"""
    parts: List[str] = [
        '<div class="sheet">\n<h1>温室效应与低碳生活练习纸</h1>\n'
        '<div class="meta">姓名：______________　日期：______________　'
        "得分：______________</div>",
    ]
    for i, q in enumerate(questions, start=1):
        parts.append(_question_block(i, q))
    if answers:
        parts.append('<div class="answers">\n<h2>参考答案</h2>')
        for i, q in enumerate(questions, start=1):
            letter: str = chr(ord("A") + q.answer)
            parts.append('<p class="answer-item">%d. %s　%s</p>' % (
                i, letter, _esc(q.explain)))
        parts.append("</div>")
    parts.append("</div>")
    return _page("温室效应与低碳生活练习纸", "\n".join(parts))


def _greenhouse_svg() -> str:
    """温室效应示意图（SVG：太阳光、地球、温室气体层）。"""
    parts: List[str] = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 500" '
        'width="100%" height="auto">',
        '<defs>',
        '<marker id="arr-sun" markerWidth="10" markerHeight="10" refX="8" '
        'refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" '
        'fill="#f9a825"/></marker>',
        '<marker id="arr-red" markerWidth="10" markerHeight="10" refX="8" '
        'refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" '
        'fill="#e53935"/></marker>',
        '<marker id="arr-green" markerWidth="10" markerHeight="10" refX="8" '
        'refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" '
        'fill="#2e7d32"/></marker>',
        "</defs>",
        '<rect x="10" y="10" width="880" height="480" rx="12" '
        'fill="#f4faf4" stroke="#a5d6a7"/>',
        '<text x="450" y="36" text-anchor="middle" font-size="18" '
        'font-weight="bold">温室效应示意图</text>',
        # 太阳
        '<circle cx="120" cy="120" r="42" fill="#ffd54f" stroke="#f9a825" '
        'stroke-width="2"/>',
        '<text x="120" y="192" text-anchor="middle" font-size="14" '
        'font-weight="bold" fill="#8d6e63">太阳</text>',
        # 太阳辐射（短波）箭头
        '<line x1="160" y1="105" x2="430" y2="265" stroke="#f9a825" '
        'stroke-width="3" marker-end="url(#arr-sun)"/>',
        '<line x1="158" y1="128" x2="445" y2="252" stroke="#f9a825" '
        'stroke-width="3" marker-end="url(#arr-sun)"/>',
        '<text x="290" y="148" font-size="13" fill="#8d6e63">'
        '太阳辐射（短波）</text>',
        # 地球
        '<circle cx="450" cy="330" r="80" fill="#4fc3f7" stroke="#0288d1" '
        'stroke-width="3"/>',
        '<text x="450" y="345" text-anchor="middle" font-size="16" '
        'font-weight="bold" fill="#ffffff">地球</text>',
        # 温室气体层（弧形，像温室的玻璃罩住地球）
        '<path d="M 300 250 A 180.6 180.6 0 0 1 600 250" fill="none" '
        'stroke="#aed581" stroke-width="26" opacity="0.85"/>',
        '<text x="450" y="150" text-anchor="middle" font-size="14" '
        'font-weight="bold" fill="#33691e">温室气体层</text>',
        # 红外辐射箭头（地表向上射入温室气体层）
        '<line x1="425" y1="250" x2="425" y2="185" stroke="#e53935" '
        'stroke-width="3" marker-end="url(#arr-red)"/>',
        '<line x1="450" y1="252" x2="450" y2="185" stroke="#e53935" '
        'stroke-width="3" marker-end="url(#arr-red)"/>',
        '<line x1="475" y1="250" x2="475" y2="185" stroke="#e53935" '
        'stroke-width="3" marker-end="url(#arr-red)"/>',
        '<text x="382" y="226" font-size="12" fill="#c62828">红外辐射</text>',
        # 热量滞留：温室气体把热量再辐射回地面（绿色虚线向下）
        '<line x1="390" y1="182" x2="390" y2="258" stroke="#2e7d32" '
        'stroke-width="3" stroke-dasharray="8 6" marker-end="url(#arr-green)"/>',
        '<line x1="510" y1="182" x2="510" y2="258" stroke="#2e7d32" '
        'stroke-width="3" stroke-dasharray="8 6" marker-end="url(#arr-green)"/>',
        '<text x="536" y="244" font-size="12" fill="#2e7d32">'
        '热量滞留（返回地面）</text>',
        # 底部说明
        '<text x="450" y="470" text-anchor="middle" font-size="12" fill="#666">'
        '太阳短波辐射使地表升温，地表发射红外辐射，温室气体吸收后把热量再'
        '辐射回地面，形成热量滞留。</text>',
        "</svg>",
    ]
    return "\n".join(parts)


def _impact_list() -> str:
    """全球变暖主要影响列表（HTML）。"""
    lis: List[str] = ["<ol>"]
    for item in IMPACTS:
        lis.append("<li>%s</li>" % _esc(item))
    lis.append("</ol>")
    return "\n".join(lis)


def _action_page() -> str:
    """低碳生活页：按 出行/用电/饮食/购物 四类列出建议。"""
    parts: List[str] = ['<div class="grid">\n%s\n</div>' % _action_cards()]
    return "\n".join(parts)


def render_demo() -> str:
    """生成温室效应示意图（SVG）与低碳生活页 HTML。"""
    chain: List[str] = []
    for i, step in enumerate(CAUSE_STEPS, start=1):
        chain.append("<li>%s</li>" % _esc(step))
    body: str = (
        _banner()
        + "\n<h2>温室效应成因链</h2>\n"
        + '<p class="chain">太阳辐射 → 地表升温 → 红外辐射 → '
        "温室气体吸收 → 热量滞留</p>\n"
        + '<ol class="steps">%s</ol>' % "\n".join(chain)
        + "\n<h2>温室效应示意图</h2>\n"
        + _greenhouse_svg()
        + "\n<h2>全球变暖的主要影响</h2>\n"
        + _impact_list()
        + "\n<h2>低碳生活建议</h2>\n"
        + _action_page()
    )
    return _page("温室效应与低碳生活示意图", body)
