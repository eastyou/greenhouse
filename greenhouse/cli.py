# -*- coding: utf-8 -*-
"""greenhouse 命令行入口。

子命令：cause / gas / impact / action / quiz / cards / sheet / demo。
"""

import argparse
import sys
from typing import List, Optional, Sequence

from .knowledge import (
    ACTIONS,
    CAUSE_STEPS,
    IMPACTS,
    QuizItem,
    actions_for,
    find_gas,
    make_questions,
    make_quiz,
    normalize_category,
    validate_count,
    validate_seed,
)
from .render import render_cards, render_demo, render_sheet, write_file


def _ensure_utf8_console() -> None:
    """尽量让 stdout/stderr 使用 UTF-8 编码，失败时静默忽略。"""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError, OSError):
            # AttributeError：流对象不支持 reconfigure（如 io.StringIO）；
            # ValueError/OSError：无法重新配置。均忽略。
            pass


def render_cause() -> str:
    """生成温室效应成因链文本（太阳辐射→地表升温→红外辐射→温室气体吸收→热量滞留）。"""
    lines: List[str] = ["【温室效应成因链】", ""]
    for i, step in enumerate(CAUSE_STEPS, start=1):
        lines.append("%d. %s" % (i, step))
        lines.append("")
    lines.append("理解记忆：太阳辐射→地表升温→红外辐射→温室气体吸收→热量滞留。")
    lines.append("说明：温室效应本身是自然现象，适度存在能让地球保持适合生命生存的"
                 "温度；只有温室气体过多、温室效应过度增强，才导致全球变暖。")
    return "\n".join(lines) + "\n"


def render_gas(name: str) -> str:
    """生成温室气体详情文本（来源与作用）。"""
    gas = find_gas(name)
    return "【温室气体】%s\n来源：%s\n作用：%s\n" % (
        gas.name, gas.source, gas.role)


def render_impact() -> str:
    """生成全球变暖主要影响文本（至少 4 条）。"""
    lines: List[str] = ["【全球变暖的主要影响】", ""]
    for i, impact in enumerate(IMPACTS, start=1):
        lines.append("%d. %s" % (i, impact))
    lines.append("")
    lines.append("全球变暖是温室效应过度增强的结果，减少温室气体排放、"
                 "践行低碳生活刻不容缓。")
    return "\n".join(lines) + "\n"


def render_action(category: str) -> str:
    """生成某类别的低碳生活建议文本。"""
    std: str = normalize_category(category)
    actions: List[str] = actions_for(std)
    lines: List[str] = ["【低碳生活建议】%s" % std, ""]
    for i, item in enumerate(actions, start=1):
        lines.append("%d. %s" % (i, item))
    return "\n".join(lines) + "\n"


def render_quiz(items: Sequence[QuizItem]) -> str:
    """生成四选一练习题文本。"""
    lines: List[str] = []
    for i, item in enumerate(items, start=1):
        lines.append("【第 %d 题】%s" % (i, item.question))
        for j, opt in enumerate(item.options):
            lines.append("%s. %s" % (chr(ord("A") + j), opt))
        lines.append("答案：%s" % chr(ord("A") + item.answer))
        lines.append("解析：%s" % item.explain)
        lines.append("")
    return "\n".join(lines) + "\n"


def _emit(output: Optional[str], content: str, default_name: str) -> int:
    """输出 HTML：指定 -o 时写入文件，否则直接打印到 stdout。"""
    if output is not None:
        write_file(output, content)
        sys.stdout.write("已生成：%s\n" % output)
        return 0
    sys.stdout.write(content)
    return 0


def _run(args: argparse.Namespace) -> int:
    """根据解析结果分派子命令并执行。"""
    command: str = args.command
    if command == "cause":
        sys.stdout.write(render_cause())
        return 0
    if command == "gas":
        sys.stdout.write(render_gas(args.name))
        return 0
    if command == "impact":
        sys.stdout.write(render_impact())
        return 0
    if command == "action":
        sys.stdout.write(render_action(args.category))
        return 0
    if command == "quiz":
        count: int = validate_count(args.count)
        seed: int = validate_seed(args.seed)
        sys.stdout.write(render_quiz(make_quiz(count, seed)))
        return 0
    if command == "cards":
        return _emit(args.output, render_cards(), "cards.html")
    if command == "sheet":
        count = validate_count(args.count)
        seed = validate_seed(args.seed)
        questions = make_questions(count, seed)
        return _emit(args.output, render_sheet(questions, args.answers),
                     "sheet.html")
    if command == "demo":
        return _emit(args.output, render_demo(), "demo.html")
    raise ValueError("未知子命令：%s" % command)


def _build_parser() -> argparse.ArgumentParser:
    """构建命令行参数解析器。"""
    parser = argparse.ArgumentParser(
        prog="greenhouse",
        description="小学科学：温室效应与低碳生活（成因、气体、影响与行动工具）",
    )
    sub = parser.add_subparsers(dest="command", metavar="子命令")

    sub.add_parser("cause", help="输出温室效应成因链（太阳辐射→热量滞留）")

    p = sub.add_parser("gas", help="输出温室气体的来源与作用")
    p.add_argument("--name", required=True, help="温室气体名称（如：二氧化碳）")

    sub.add_parser("impact", help="输出全球变暖的主要影响")

    p = sub.add_parser("action", help="输出某类别的低碳生活建议")
    p.add_argument("--category", required=True,
                   help="建议类别（出行/用电/饮食/购物）")

    p = sub.add_parser("quiz", help="四选一练习题（成因/气体/影响/低碳措施）")
    p.add_argument("--count", type=int, default=10, help="题目数量（1-30）")
    p.add_argument("--seed", type=int, default=1, help="随机种子（0-2147483647）")

    p = sub.add_parser("cards", help="生成温室气体卡与低碳行动卡 HTML")
    p.add_argument("-o", "--output", default=None, help="输出 HTML 文件路径")

    p = sub.add_parser("sheet", help="生成 A4 练习纸 HTML（混合四类题目）")
    p.add_argument("--count", type=int, default=8, help="题目数量（1-30）")
    p.add_argument("--seed", type=int, default=1, help="随机种子（0-2147483647）")
    p.add_argument("--answers", action="store_true", help="附加答案页")
    p.add_argument("-o", "--output", default=None, help="输出 HTML 文件路径")

    p = sub.add_parser("demo", help="生成温室效应示意图与低碳生活页 HTML")
    p.add_argument("-o", "--output", default=None, help="输出 HTML 文件路径")

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    """命令行主入口：成功返回 0，输入非法或写文件失败返回 2。"""
    _ensure_utf8_console()
    parser = _build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.error("请指定子命令："
                     "cause/gas/impact/action/quiz/cards/sheet/demo")
    try:
        return _run(args)
    except (TypeError, ValueError) as exc:
        sys.stderr.write("错误：%s\n" % exc)
        return 2
