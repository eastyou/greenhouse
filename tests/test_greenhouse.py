# -*- coding: utf-8 -*-
"""greenhouse 项目单元测试：知识数据、校验、题目生成、渲染与命令行。"""

import contextlib
import io
import os
import tempfile
import unittest
from html.parser import HTMLParser
from typing import List, Sequence, Tuple

from greenhouse import (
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
    render_cards,
    render_demo,
    render_sheet,
)
from greenhouse.cli import main
from greenhouse.knowledge import QUIZ_CATEGORIES, validate_count, validate_seed
from greenhouse.render import write_file


def _run_cli(argv: Sequence[str]) -> Tuple[int, str, str]:
    """运行 main 并捕获 stdout / stderr，返回 (退出码, stdout, stderr)。"""
    out = io.StringIO()
    err = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


def _parse_ok(text: str) -> bool:
    """用 html.parser 解析文本，不抛异常即为可解析。"""
    parser = HTMLParser()
    parser.feed(text)
    parser.close()
    return True


def _make_question(category: str = "成因排序",
                   question: str = "测试题目？",
                   options: List[str] = None,
                   answer: int = 0,
                   explain: str = "测试解析") -> Question:
    if options is None:
        options = ["太阳辐射", "地表升温", "红外辐射", "热量滞留"]
    return Question(category=category, question=question,
                    options=options, answer=answer, explain=explain)


class KnowledgeDataTest(unittest.TestCase):
    """知识数据完整性测试。"""

    def test_cause_steps_five(self) -> None:
        self.assertEqual(len(CAUSE_STEPS), 5)

    def test_cause_steps_nonempty(self) -> None:
        for step in CAUSE_STEPS:
            self.assertTrue(step)

    def test_cause_first_sun_radiation(self) -> None:
        self.assertIn("太阳辐射", CAUSE_STEPS[0])

    def test_cause_second_surface_warming(self) -> None:
        self.assertIn("地表升温", CAUSE_STEPS[1])

    def test_cause_third_infrared(self) -> None:
        self.assertIn("红外辐射", CAUSE_STEPS[2])

    def test_cause_fourth_gas_absorb(self) -> None:
        self.assertIn("温室气体吸收", CAUSE_STEPS[3])

    def test_cause_fifth_heat_retained(self) -> None:
        self.assertIn("热量滞留", CAUSE_STEPS[4])

    def test_gases_at_least_four(self) -> None:
        self.assertGreaterEqual(len(GASES), 4)

    def test_gases_names_unique(self) -> None:
        names = [item.name for item in GASES]
        self.assertEqual(len(names), len(set(names)))

    def test_gases_fields_nonempty(self) -> None:
        for item in GASES:
            self.assertTrue(item.name)
            self.assertTrue(item.source)
            self.assertTrue(item.role)

    def test_gases_has_co2(self) -> None:
        names = [item.name for item in GASES]
        self.assertIn("二氧化碳", names)

    def test_gases_has_methane(self) -> None:
        names = [item.name for item in GASES]
        self.assertIn("甲烷", names)

    def test_gases_has_vapor(self) -> None:
        names = [item.name for item in GASES]
        self.assertIn("水蒸气", names)

    def test_gases_has_n2o(self) -> None:
        names = [item.name for item in GASES]
        self.assertIn("一氧化二氮", names)

    def test_gas_is_dataclass_instance(self) -> None:
        for item in GASES:
            self.assertIsInstance(item, Gas)

    def test_gas_names_list_matches(self) -> None:
        self.assertEqual(GAS_NAMES, [item.name for item in GASES])

    def test_impacts_at_least_four(self) -> None:
        self.assertGreaterEqual(len(IMPACTS), 4)

    def test_impacts_nonempty(self) -> None:
        for item in IMPACTS:
            self.assertTrue(item)

    def test_impacts_mention_sea_level(self) -> None:
        self.assertTrue(any("海平面上升" in item for item in IMPACTS))

    def test_impacts_mention_extreme_weather(self) -> None:
        self.assertTrue(any("极端天气" in item for item in IMPACTS))

    def test_impacts_mention_glacier(self) -> None:
        self.assertTrue(any("冰川融化" in item for item in IMPACTS))

    def test_actions_four_categories(self) -> None:
        self.assertEqual(len(ACTIONS), 4)
        self.assertIn("出行", ACTIONS)
        self.assertIn("用电", ACTIONS)
        self.assertIn("饮食", ACTIONS)
        self.assertIn("购物", ACTIONS)

    def test_actions_each_at_least_four(self) -> None:
        for category, items in ACTIONS.items():
            self.assertGreaterEqual(len(items), 4, category)

    def test_actions_items_nonempty(self) -> None:
        for items in ACTIONS.values():
            for item in items:
                self.assertTrue(item)

    def test_category_names_matches(self) -> None:
        self.assertEqual(CATEGORY_NAMES, list(ACTIONS.keys()))

    def test_sheet_categories_four(self) -> None:
        self.assertEqual(len(CATEGORIES), 4)
        self.assertIn("成因排序", CATEGORIES)
        self.assertIn("气体配对", CATEGORIES)
        self.assertIn("影响选择", CATEGORIES)
        self.assertIn("低碳措施分类", CATEGORIES)

    def test_quiz_categories_four(self) -> None:
        self.assertEqual(len(QUIZ_CATEGORIES), 4)


class NormalizeGasTest(unittest.TestCase):
    """normalize_gas 温室气体名校验测试。"""

    def test_normalize_co2(self) -> None:
        self.assertEqual(normalize_gas("二氧化碳"), "二氧化碳")

    def test_normalize_strips_whitespace(self) -> None:
        self.assertEqual(normalize_gas(" 甲烷 "), "甲烷")

    def test_normalize_unknown_raises(self) -> None:
        with self.assertRaises(ValueError):
            normalize_gas("氟利昂")

    def test_normalize_unknown_lists_options(self) -> None:
        with self.assertRaises(ValueError) as cm:
            normalize_gas("氟利昂")
        message = str(cm.exception)
        self.assertIn("未知温室气体", message)
        self.assertIn("可选值", message)
        self.assertIn("二氧化碳", message)
        self.assertIn("甲烷", message)

    def test_normalize_empty_raises(self) -> None:
        with self.assertRaises(ValueError):
            normalize_gas("")

    def test_normalize_blank_raises(self) -> None:
        with self.assertRaises(ValueError):
            normalize_gas("   ")

    def test_normalize_none_raises(self) -> None:
        with self.assertRaises(ValueError):
            normalize_gas(None)

    def test_normalize_non_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            normalize_gas(123)


class NormalizeCategoryTest(unittest.TestCase):
    """normalize_category 低碳类别校验测试。"""

    def test_normalize_travel(self) -> None:
        self.assertEqual(normalize_category("出行"), "出行")

    def test_normalize_strips_whitespace(self) -> None:
        self.assertEqual(normalize_category(" 用电 "), "用电")

    def test_normalize_unknown_raises(self) -> None:
        with self.assertRaises(ValueError):
            normalize_category("居住")

    def test_normalize_unknown_lists_options(self) -> None:
        with self.assertRaises(ValueError) as cm:
            normalize_category("居住")
        message = str(cm.exception)
        self.assertIn("未知类别", message)
        self.assertIn("可选值", message)
        self.assertIn("出行", message)
        self.assertIn("购物", message)

    def test_normalize_empty_raises(self) -> None:
        with self.assertRaises(ValueError):
            normalize_category("")

    def test_normalize_blank_raises(self) -> None:
        with self.assertRaises(ValueError):
            normalize_category("　")

    def test_normalize_none_raises(self) -> None:
        with self.assertRaises(ValueError):
            normalize_category(None)

    def test_normalize_non_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            normalize_category(1)


class FindGasTest(unittest.TestCase):
    """find_gas 温室气体查询测试。"""

    def test_find_co2(self) -> None:
        item = find_gas("二氧化碳")
        self.assertEqual(item.name, "二氧化碳")
        self.assertTrue(item.source)
        self.assertTrue(item.role)

    def test_find_returns_gas(self) -> None:
        item = find_gas("甲烷")
        self.assertIsInstance(item, Gas)

    def test_find_strips_whitespace(self) -> None:
        item = find_gas(" 水蒸气 ")
        self.assertEqual(item.name, "水蒸气")

    def test_find_unknown_raises(self) -> None:
        with self.assertRaises(ValueError) as cm:
            find_gas("氦气")
        self.assertIn("可选值", str(cm.exception))

    def test_find_all_names_work(self) -> None:
        for name in GAS_NAMES:
            item = find_gas(name)
            self.assertEqual(item.name, name)


class ActionsForTest(unittest.TestCase):
    """actions_for 低碳建议查询测试。"""

    def test_actions_travel(self) -> None:
        items = actions_for("出行")
        self.assertGreaterEqual(len(items), 4)
        self.assertTrue(any("步行" in item for item in items))

    def test_actions_electricity(self) -> None:
        items = actions_for("用电")
        self.assertGreaterEqual(len(items), 4)
        self.assertTrue(any("随手关灯" in item for item in items))

    def test_actions_diet(self) -> None:
        items = actions_for("饮食")
        self.assertGreaterEqual(len(items), 4)
        self.assertTrue(any("浪费" in item for item in items))

    def test_actions_shopping(self) -> None:
        items = actions_for("购物")
        self.assertGreaterEqual(len(items), 4)
        self.assertTrue(any("一次性" in item for item in items))

    def test_actions_unknown_raises(self) -> None:
        with self.assertRaises(ValueError) as cm:
            actions_for("居住")
        self.assertIn("可选值", str(cm.exception))

    def test_actions_none_raises(self) -> None:
        with self.assertRaises(ValueError):
            actions_for(None)

    def test_actions_all_categories(self) -> None:
        for category in CATEGORY_NAMES:
            self.assertGreaterEqual(len(actions_for(category)), 4)


class ValidateCountSeedTest(unittest.TestCase):
    """count 与 seed 边界校验测试。"""

    def test_validate_count_min(self) -> None:
        self.assertEqual(validate_count(1), 1)

    def test_validate_count_max(self) -> None:
        self.assertEqual(validate_count(30), 30)

    def test_validate_count_zero_raises(self) -> None:
        with self.assertRaises(ValueError):
            validate_count(0)

    def test_validate_count_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            validate_count(-1)

    def test_validate_count_over_raises(self) -> None:
        with self.assertRaises(ValueError):
            validate_count(31)

    def test_validate_count_bool_raises(self) -> None:
        with self.assertRaises(ValueError):
            validate_count(True)

    def test_validate_count_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            validate_count("10")

    def test_validate_seed_min(self) -> None:
        self.assertEqual(validate_seed(0), 0)

    def test_validate_seed_max(self) -> None:
        self.assertEqual(validate_seed(2 ** 31 - 1), 2 ** 31 - 1)

    def test_validate_seed_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            validate_seed(-1)

    def test_validate_seed_over_raises(self) -> None:
        with self.assertRaises(ValueError):
            validate_seed(2 ** 31)

    def test_validate_seed_bool_raises(self) -> None:
        with self.assertRaises(ValueError):
            validate_seed(False)


class MakeQuizTest(unittest.TestCase):
    """make_quiz 题目生成测试。"""

    def test_quiz_count_matches(self) -> None:
        self.assertEqual(len(make_quiz(10, 1)), 10)

    def test_quiz_options_four(self) -> None:
        for item in make_quiz(5, 1):
            self.assertEqual(len(item.options), 4)

    def test_quiz_options_unique(self) -> None:
        for item in make_quiz(10, 1):
            self.assertEqual(len(set(item.options)), 4)

    def test_quiz_answer_in_range(self) -> None:
        for item in make_quiz(10, 1):
            self.assertGreaterEqual(item.answer, 0)
            self.assertLess(item.answer, 4)

    def test_quiz_answer_matches_option(self) -> None:
        for item in make_quiz(10, 1):
            self.assertTrue(item.options[item.answer])

    def test_quiz_question_nonempty(self) -> None:
        for item in make_quiz(10, 1):
            self.assertTrue(item.question)

    def test_quiz_explain_nonempty(self) -> None:
        for item in make_quiz(10, 1):
            self.assertTrue(item.explain)

    def test_quiz_same_seed_same(self) -> None:
        a = make_quiz(10, 42)
        b = make_quiz(10, 42)
        self.assertEqual(a, b)

    def test_quiz_diff_seed_diff(self) -> None:
        a = make_quiz(30, 1)
        b = make_quiz(30, 2)
        self.assertNotEqual(a, b)

    def test_quiz_count_30_ok(self) -> None:
        items = make_quiz(30, 7)
        self.assertEqual(len(items), 30)

    def test_quiz_count_zero_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(0, 1)

    def test_quiz_count_over_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(31, 1)

    def test_quiz_seed_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(5, -1)

    def test_quiz_seed_over_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(5, 2 ** 31)

    def test_quiz_items_are_quizitem(self) -> None:
        for item in make_quiz(3, 1):
            self.assertIsInstance(item, QuizItem)

    def test_quiz_seed_0_works(self) -> None:
        items = make_quiz(4, 0)
        self.assertEqual(len(items), 4)


class MakeQuestionsTest(unittest.TestCase):
    """make_questions 练习纸题目生成测试。"""

    def test_questions_count_matches(self) -> None:
        self.assertEqual(len(make_questions(8, 1)), 8)

    def test_questions_categories_cycle(self) -> None:
        items = make_questions(4, 1)
        cats = {q.category for q in items}
        self.assertEqual(cats, set(CATEGORIES))

    def test_questions_category_valid(self) -> None:
        for q in make_questions(10, 1):
            self.assertIn(q.category, CATEGORIES)

    def test_questions_same_seed_same(self) -> None:
        a = make_questions(8, 9)
        b = make_questions(8, 9)
        self.assertEqual(a, b)

    def test_questions_diff_seed_diff(self) -> None:
        a = make_questions(30, 1)
        b = make_questions(30, 3)
        self.assertNotEqual(a, b)

    def test_questions_options_unique(self) -> None:
        for q in make_questions(8, 1):
            self.assertEqual(len(set(q.options)), 4)

    def test_questions_options_four(self) -> None:
        for q in make_questions(8, 1):
            self.assertEqual(len(q.options), 4)

    def test_questions_answer_valid(self) -> None:
        for q in make_questions(8, 1):
            self.assertIn(q.answer, range(4))

    def test_questions_count_zero_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(0, 1)

    def test_questions_count_over_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(31, 1)

    def test_questions_seed_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(5, -1)

    def test_questions_seed_over_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(5, 2 ** 31)

    def test_questions_are_question(self) -> None:
        for q in make_questions(3, 1):
            self.assertIsInstance(q, Question)


class RenderTest(unittest.TestCase):
    """HTML / SVG 渲染测试。"""

    def test_cards_parses(self) -> None:
        self.assertTrue(_parse_ok(render_cards()))

    def test_cards_contains_gas_names(self) -> None:
        html_text = render_cards()
        self.assertIn("二氧化碳", html_text)
        self.assertIn("甲烷", html_text)
        self.assertIn("水蒸气", html_text)
        self.assertIn("一氧化二氮", html_text)

    def test_cards_contains_categories(self) -> None:
        html_text = render_cards()
        self.assertIn("出行", html_text)
        self.assertIn("用电", html_text)
        self.assertIn("饮食", html_text)
        self.assertIn("购物", html_text)

    def test_cards_mentions_source_role(self) -> None:
        html_text = render_cards()
        self.assertIn("来源", html_text)
        self.assertIn("作用", html_text)

    def test_cards_mentions_action(self) -> None:
        self.assertIn("低碳行动", render_cards())

    def test_cards_mentions_natural_note(self) -> None:
        self.assertIn("温室效应本身是自然现象", render_cards())

    def test_sheet_parses(self) -> None:
        questions = make_questions(4, 1)
        self.assertTrue(_parse_ok(render_sheet(questions, False)))

    def test_sheet_no_answers_by_default(self) -> None:
        questions = make_questions(4, 1)
        self.assertNotIn("参考答案", render_sheet(questions, False))

    def test_sheet_answers_page(self) -> None:
        questions = make_questions(4, 1)
        self.assertIn("参考答案", render_sheet(questions, True))

    def test_sheet_escapes_special_chars(self) -> None:
        q = _make_question(question='<script>alert("x")</script>&',
                           options=["<b>A</b>", "正常", "选项三", "选项四"],
                           answer=1, explain="测试<&")
        html_text = render_sheet([q], True)
        self.assertIn("&lt;script&gt;", html_text)
        self.assertIn("&quot;x&quot;", html_text)
        self.assertIn("&lt;b&gt;A&lt;/b&gt;", html_text)
        self.assertNotIn("<script>alert", html_text)

    def test_sheet_empty_questions(self) -> None:
        html_text = render_sheet([], False)
        self.assertTrue(html_text)
        self.assertIn("练习纸", html_text)

    def test_sheet_title(self) -> None:
        questions = make_questions(2, 1)
        self.assertIn("温室效应与低碳生活练习纸", render_sheet(questions, False))

    def test_sheet_contains_categories(self) -> None:
        questions = make_questions(4, 1)
        html_text = render_sheet(questions, False)
        for q in questions:
            self.assertIn(q.category, html_text)

    def test_demo_parses(self) -> None:
        self.assertTrue(_parse_ok(render_demo()))

    def test_demo_has_svg(self) -> None:
        self.assertIn("<svg", render_demo())

    def test_demo_contains_gas_layer(self) -> None:
        self.assertIn("温室气体层", render_demo())

    def test_demo_contains_low_carbon(self) -> None:
        html_text = render_demo()
        self.assertIn("低碳生活", html_text)
        self.assertIn("购物", html_text)

    def test_demo_contains_cause_chain(self) -> None:
        html_text = render_demo()
        self.assertIn("太阳辐射 → 地表升温", html_text)
        self.assertIn("热量滞留", html_text)

    def test_demo_has_circles(self) -> None:
        self.assertIn("<circle", render_demo())

    def test_demo_has_layer_path(self) -> None:
        self.assertIn("<path", render_demo())

    def test_demo_has_lines(self) -> None:
        self.assertIn("<line", render_demo())

    def test_demo_contains_impacts(self) -> None:
        html_text = render_demo()
        self.assertIn("海平面上升", html_text)
        self.assertIn("极端天气", html_text)


class WriteFileTest(unittest.TestCase):
    """文件写入测试。"""

    def test_write_file_success(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "out.html")
            write_file(path, "<p>你好</p>")
            with open(path, encoding="utf-8") as fh:
                self.assertEqual(fh.read(), "<p>你好</p>")

    def test_write_file_to_directory_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError) as cm:
                write_file(tmp, "<p>x</p>")
            self.assertIn("写入文件失败", str(cm.exception))

    def test_write_file_empty_path_raises(self) -> None:
        with self.assertRaises(ValueError):
            write_file("", "x")

    def test_write_file_unicode_content(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "中文.html")
            write_file(path, "二氧化碳与甲烷")
            with open(path, encoding="utf-8") as fh:
                self.assertEqual(fh.read(), "二氧化碳与甲烷")


class CliTest(unittest.TestCase):
    """命令行行为测试。"""

    def test_cli_cause_exit_zero(self) -> None:
        code, out, _ = _run_cli(["cause"])
        self.assertEqual(code, 0)
        self.assertIn("温室效应成因链", out)

    def test_cli_cause_contains_chain(self) -> None:
        _, out, _ = _run_cli(["cause"])
        self.assertIn("太阳辐射", out)
        self.assertIn("地表升温", out)
        self.assertIn("红外辐射", out)
        self.assertIn("温室气体吸收", out)
        self.assertIn("热量滞留", out)

    def test_cli_cause_mentions_natural(self) -> None:
        _, out, _ = _run_cli(["cause"])
        self.assertIn("温室效应本身是自然现象", out)
        self.assertIn("过度增强", out)

    def test_cli_cause_has_steps(self) -> None:
        _, out, _ = _run_cli(["cause"])
        self.assertIn("1. ", out)
        self.assertIn("5. ", out)

    def test_cli_gas_co2(self) -> None:
        code, out, _ = _run_cli(["gas", "--name", "二氧化碳"])
        self.assertEqual(code, 0)
        self.assertIn("温室气体", out)
        self.assertIn("来源", out)
        self.assertIn("作用", out)

    def test_cli_gas_methane(self) -> None:
        code, out, _ = _run_cli(["gas", "--name", "甲烷"])
        self.assertEqual(code, 0)
        self.assertIn("甲烷", out)

    def test_cli_gas_all_names(self) -> None:
        for name in GAS_NAMES:
            code, out, _ = _run_cli(["gas", "--name", name])
            self.assertEqual(code, 0)
            self.assertIn(name, out)

    def test_cli_gas_unknown_returns_two(self) -> None:
        code, _, err = _run_cli(["gas", "--name", "氟利昂"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)
        self.assertIn("可选值", err)
        self.assertIn("二氧化碳", err)

    def test_cli_impact_exit_zero(self) -> None:
        code, out, _ = _run_cli(["impact"])
        self.assertEqual(code, 0)
        self.assertIn("全球变暖的主要影响", out)

    def test_cli_impact_mentions_effects(self) -> None:
        _, out, _ = _run_cli(["impact"])
        self.assertIn("海平面上升", out)
        self.assertIn("极端天气", out)
        self.assertIn("冰川融化", out)

    def test_cli_impact_has_at_least_four(self) -> None:
        _, out, _ = _run_cli(["impact"])
        for i in range(1, 5):
            self.assertIn("%d. " % i, out)

    def test_cli_action_travel(self) -> None:
        code, out, _ = _run_cli(["action", "--category", "出行"])
        self.assertEqual(code, 0)
        self.assertIn("低碳生活建议", out)
        self.assertIn("步行", out)
        self.assertIn("公交", out)

    def test_cli_action_electricity(self) -> None:
        code, out, _ = _run_cli(["action", "--category", "用电"])
        self.assertEqual(code, 0)
        self.assertIn("随手关灯", out)

    def test_cli_action_diet(self) -> None:
        code, out, _ = _run_cli(["action", "--category", "饮食"])
        self.assertEqual(code, 0)
        self.assertIn("浪费", out)

    def test_cli_action_shopping(self) -> None:
        code, out, _ = _run_cli(["action", "--category", "购物"])
        self.assertEqual(code, 0)
        self.assertIn("购物袋", out)

    def test_cli_action_all_categories(self) -> None:
        for category in CATEGORY_NAMES:
            code, out, _ = _run_cli(["action", "--category", category])
            self.assertEqual(code, 0)
            self.assertIn("低碳生活建议", out)

    def test_cli_action_unknown_returns_two(self) -> None:
        code, _, err = _run_cli(["action", "--category", "居住"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)
        self.assertIn("可选值", err)
        self.assertIn("出行", err)

    def test_cli_quiz_exit_zero(self) -> None:
        code, out, _ = _run_cli(["quiz", "--count", "5", "--seed", "1"])
        self.assertEqual(code, 0)
        self.assertIn("第 1 题", out)
        self.assertIn("答案：", out)

    def test_cli_quiz_count_zero_returns_two(self) -> None:
        code, _, err = _run_cli(["quiz", "--count", "0"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_cli_quiz_count_over_returns_two(self) -> None:
        code, _, _ = _run_cli(["quiz", "--count", "31"])
        self.assertEqual(code, 2)

    def test_cli_quiz_seed_over_returns_two(self) -> None:
        code, _, _ = _run_cli(["quiz", "--count", "5", "--seed", "2147483648"])
        self.assertEqual(code, 2)

    def test_cli_quiz_seed_negative_returns_two(self) -> None:
        code, _, _ = _run_cli(["quiz", "--count", "5", "--seed", "-1"])
        self.assertEqual(code, 2)

    def test_cli_quiz_same_seed_same_output(self) -> None:
        a = _run_cli(["quiz", "--count", "6", "--seed", "7"])
        b = _run_cli(["quiz", "--count", "6", "--seed", "7"])
        self.assertEqual(a[0], 0)
        self.assertEqual(a[1], b[1])

    def test_cli_quiz_diff_seed_diff_output(self) -> None:
        a = _run_cli(["quiz", "--count", "30", "--seed", "1"])
        b = _run_cli(["quiz", "--count", "30", "--seed", "2"])
        self.assertNotEqual(a[1], b[1])

    def test_cli_cards_writes_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "cards.html")
            code, out, _ = _run_cli(["cards", "-o", path])
            self.assertEqual(code, 0)
            self.assertIn("已生成", out)
            with open(path, encoding="utf-8") as fh:
                self.assertIn("温室效应知识卡", fh.read())

    def test_cli_cards_stdout_when_no_output(self) -> None:
        code, out, _ = _run_cli(["cards"])
        self.assertEqual(code, 0)
        self.assertIn("<!DOCTYPE html>", out)

    def test_cli_sheet_writes_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "sheet.html")
            code, _, _ = _run_cli(["sheet", "--count", "8", "--seed", "1",
                                   "-o", path])
            self.assertEqual(code, 0)
            with open(path, encoding="utf-8") as fh:
                content = fh.read()
                self.assertIn("练习纸", content)
                self.assertNotIn("参考答案", content)

    def test_cli_sheet_with_answers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "sheet.html")
            code, _, _ = _run_cli(["sheet", "--count", "8", "--seed", "1",
                                   "--answers", "-o", path])
            self.assertEqual(code, 0)
            with open(path, encoding="utf-8") as fh:
                self.assertIn("参考答案", fh.read())

    def test_cli_sheet_count_zero_returns_two(self) -> None:
        code, _, err = _run_cli(["sheet", "--count", "0"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_cli_sheet_count_over_returns_two(self) -> None:
        code, _, _ = _run_cli(["sheet", "--count", "31"])
        self.assertEqual(code, 2)

    def test_cli_sheet_seed_negative_returns_two(self) -> None:
        code, _, _ = _run_cli(["sheet", "--count", "8", "--seed", "-2"])
        self.assertEqual(code, 2)

    def test_cli_demo_writes_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "demo.html")
            code, _, _ = _run_cli(["demo", "-o", path])
            self.assertEqual(code, 0)
            with open(path, encoding="utf-8") as fh:
                self.assertIn("温室效应示意图", fh.read())

    def test_cli_demo_stdout_when_no_output(self) -> None:
        code, out, _ = _run_cli(["demo"])
        self.assertEqual(code, 0)
        self.assertIn("<svg", out)

    def test_cli_no_command_errors(self) -> None:
        with self.assertRaises(SystemExit) as cm:
            _run_cli([])
        self.assertEqual(cm.exception.code, 2)

    def test_cli_unknown_command_errors(self) -> None:
        with self.assertRaises(SystemExit) as cm:
            _run_cli(["frobnicate"])
        self.assertEqual(cm.exception.code, 2)

    def test_cli_missing_name_errors(self) -> None:
        with self.assertRaises(SystemExit) as cm:
            _run_cli(["gas"])
        self.assertEqual(cm.exception.code, 2)

    def test_cli_missing_category_errors(self) -> None:
        with self.assertRaises(SystemExit) as cm:
            _run_cli(["action"])
        self.assertEqual(cm.exception.code, 2)

    def test_cli_help_exits_zero(self) -> None:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as cm:
            main(["--help"])
        self.assertEqual(cm.exception.code, 0)
        self.assertIn("cause", out.getvalue())
        self.assertIn("gas", out.getvalue())
        self.assertIn("impact", out.getvalue())
        self.assertIn("action", out.getvalue())
        self.assertIn("quiz", out.getvalue())
        self.assertIn("cards", out.getvalue())
        self.assertIn("sheet", out.getvalue())
        self.assertIn("demo", out.getvalue())

    def test_cli_main_returns_int(self) -> None:
        code, out, _ = _run_cli(["cause"])
        self.assertIsInstance(code, int)
        self.assertIn("成因链", out)


if __name__ == "__main__":
    unittest.main()
