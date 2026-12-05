# -*- coding: utf-8 -*-
"""greenhouse 核心知识模块：温室效应知识数据、输入校验与题目生成。

数据说明：
- 温室效应成因链：太阳辐射→地表升温→红外辐射→温室气体吸收→热量滞留；
- 主要温室气体：二氧化碳、甲烷、水蒸气、一氧化二氮（各含来源与作用）；
- 全球变暖影响：至少 4 条；
- 低碳生活建议：按 出行/用电/饮食/购物 四类，每类至少 4 条。
"""

import random
from dataclasses import dataclass
from typing import Dict, List

# 练习纸题目分类（四类混合）。
CATEGORIES: List[str] = ["成因排序", "气体配对", "影响选择", "低碳措施分类"]

# 四选一练习题目分类。
QUIZ_CATEGORIES: List[str] = ["成因", "气体", "影响", "低碳措施"]


@dataclass(frozen=True)
class Gas:
    """一种温室气体的知识数据。"""

    name: str
    source: str
    role: str


@dataclass(frozen=True)
class QuizItem:
    """四选一单选题（quiz 命令）。"""

    question: str
    options: List[str]
    answer: int  # 正确答案在 options 中的下标（0..3）
    explain: str


@dataclass(frozen=True)
class Question:
    """练习纸题目（sheet 命令）。"""

    category: str
    question: str
    options: List[str]
    answer: int  # 正确答案在 options 中的下标（0..3）
    explain: str


# 温室效应成因链（五步）。
CAUSE_STEPS: List[str] = [
    "太阳辐射：太阳以短波辐射（可见光等）到达地球表面，为地球带来热量。",
    "地表升温：地球表面吸收太阳辐射后温度升高。",
    "红外辐射：地表升温后向外发射长波红外辐射（地表辐射热）。",
    "温室气体吸收：大气中的二氧化碳、甲烷、水蒸气等温室气体吸收一部分红外辐射。",
    "热量滞留：温室气体把吸收的热量再辐射回地面，像温室的玻璃一样留住热量，"
    "使地球保持温暖。",
]

# 内置温室气体数据（至少 4 种；名称互不重复、字段非空，模块加载时校验）。
GASES: List[Gas] = [
    Gas(
        name="二氧化碳",
        source="动植物呼吸与遗体分解、火山喷发，以及煤、石油、天然气等化石燃料"
               "燃烧和工业生产排放",
        role="最主要的温室气体，大量吸收地表红外辐射；人类大量燃烧化石燃料使其"
             "浓度不断升高，是全球变暖的主要推手",
    ),
    Gas(
        name="甲烷",
        source="湿地和稻田中的微生物活动、反刍动物（牛、羊）消化、天然气开采泄漏、"
               "垃圾填埋",
        role="温室效应按单位质量约为二氧化碳的 20 多倍，大气中含量较少，"
             "是第二大人为温室气体",
    ),
    Gas(
        name="水蒸气",
        source="海洋、湖泊、河流等水体蒸发，植物蒸腾作用",
        role="大气中含量最丰富的自然温室气体，参与水循环，对地表温度有重要调节"
             "作用；其含量主要由气温自然决定",
    ),
    Gas(
        name="一氧化二氮",
        source="农业氮肥使用、化石燃料与生物质燃烧、部分工业生产和污水处理",
        role="温室效应按单位质量约为二氧化碳的 300 倍，同时会破坏臭氧层，"
             "浓度虽低但作用显著",
    ),
]

# 温室气体名称列表（供错误提示列出可选值）。
GAS_NAMES: List[str] = [item.name for item in GASES]

# 全球变暖的主要影响（至少 4 条）。
IMPACTS: List[str] = [
    "海平面上升：冰川和两极冰盖融化、海水受热膨胀，沿海低地与岛屿面临被淹没风险。",
    "极端天气增多：高温热浪、暴雨洪涝、干旱和强台风等极端天气更加频繁、更加强烈。",
    "冰川融化：高山冰川与两极冰盖加速融化，影响淡水供应并威胁依赖冰雪的生态系统。",
    "生态系统受影响：动植物栖息地改变，部分物种难以适应而面临灭绝，珊瑚礁发生白化。",
    "农业与粮食安全：气温与降水模式改变影响农作物生长，可能导致粮食减产、"
    "影响食品安全。",
]

# 低碳生活建议：类别 -> 建议列表（每类至少 4 条）。
ACTIONS: Dict[str, List[str]] = {
    "出行": [
        "短距离步行或骑自行车，尽量少开车",
        "多乘坐公交、地铁等公共交通出行",
        "出行尽量拼车，优先选用电动汽车",
        "长途出行优先选择高铁、火车，少乘飞机",
        "减少不必要出行，尽量远程办公、在线会议",
    ],
    "用电": [
        "随手关灯，离开房间及时关闭电器电源",
        "选用节能灯泡和一级能效电器",
        "夏季空调不低于 26 度，冬季不高于 20 度",
        "电器不用时拔掉插头，减少待机耗电",
        "优先使用太阳能等清洁能源发电",
    ],
    "饮食": [
        "按需点餐、践行光盘行动，减少食物浪费",
        "多吃蔬菜水果，适量减少肉类消费",
        "购买本地当季食材，减少长途运输碳排放",
        "自带水杯和餐具，少用一次性餐具",
        "少买过度包装的加工食品",
    ],
    "购物": [
        "自带购物袋，减少使用一次性塑料袋",
        "少用纸巾、纸杯、瓶装水等一次性用品",
        "选购节能环保、可循环利用的商品",
        "旧物再利用，支持二手交换与回收",
        "理性消费，不盲目追求新款与多买",
    ],
}

# 低碳生活类别列表（供错误提示列出可选值）。
CATEGORY_NAMES: List[str] = list(ACTIONS.keys())


def validate_count(count: int) -> int:
    """校验题目数量，必须是 1 到 30 之间的整数（bool 不算数值）。"""
    if isinstance(count, bool) or not isinstance(count, int):
        raise ValueError("count 必须是 1 到 30 之间的整数")
    if count < 1 or count > 30:
        raise ValueError("count 必须是 1 到 30 之间的整数")
    return count


def validate_seed(seed: int) -> int:
    """校验随机种子，必须是 0 到 2**31-1 之间的整数（bool 不算数值）。"""
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed 必须是 0 到 2147483647 之间的整数")
    if seed < 0 or seed > 2 ** 31 - 1:
        raise ValueError("seed 必须是 0 到 2147483647 之间的整数")
    return seed


def normalize_gas(text: str) -> str:
    """校验并规范化温室气体名称，未知名称抛出中文 ValueError 并列出可选值。

    参数 text 为外部输入（命令行 --gas）。
    """
    if not isinstance(text, str):
        raise ValueError("温室气体名称必须是字符串，可选值：%s"
                         % "、".join(GAS_NAMES))
    name: str = text.strip()
    for item in GASES:
        if name == item.name:
            return item.name
    raise ValueError("未知温室气体：%s，可选值：%s"
                     % (text, "、".join(GAS_NAMES)))


def normalize_category(text: str) -> str:
    """校验并规范化低碳生活类别，未知类别抛出中文 ValueError 并列出可选值。

    参数 text 为外部输入（命令行 --category）。
    """
    if not isinstance(text, str):
        raise ValueError("类别必须是字符串，可选值：%s"
                         % "、".join(CATEGORY_NAMES))
    cat: str = text.strip()
    for name in CATEGORY_NAMES:
        if cat == name:
            return name
    raise ValueError("未知类别：%s，可选值：%s"
                     % (text, "、".join(CATEGORY_NAMES)))


def find_gas(name: str) -> Gas:
    """按名称查找温室气体，返回 Gas；未知名称抛出中文 ValueError。"""
    std: str = normalize_gas(name)
    for item in GASES:
        if item.name == std:
            return item
    raise ValueError("未知温室气体：%s，可选值：%s"
                     % (name, "、".join(GAS_NAMES)))


def actions_for(category: str) -> List[str]:
    """返回该类别的低碳生活建议列表；未知类别抛出中文 ValueError。"""
    std: str = normalize_category(category)
    actions: List[str] = ACTIONS.get(std, [])
    if not actions:
        raise ValueError("「%s」类别暂无低碳生活建议，可选值：%s"
                         % (category, "、".join(CATEGORY_NAMES)))
    return actions


def _validate_module() -> None:
    """模块加载校验：成因链、温室气体、影响与低碳建议数据完整合法。"""
    if len(CAUSE_STEPS) != 5:
        raise ValueError("CAUSE_STEPS 应为 5 步成因链")
    for step in CAUSE_STEPS:
        if not step:
            raise ValueError("CAUSE_STEPS 存在空字段，请检查知识数据")
    if len(GASES) < 4:
        raise ValueError("GASES 至少需要 4 种温室气体")
    names: List[str] = [item.name for item in GASES]
    if len(names) != len(set(names)):
        raise ValueError("GASES 名称存在重复，请检查知识数据")
    for item in GASES:
        if not item.name or not item.source or not item.role:
            raise ValueError("GASES 存在空字段，请检查知识数据")
    if len(IMPACTS) < 4:
        raise ValueError("IMPACTS 至少需要 4 条影响")
    for item in IMPACTS:
        if not item:
            raise ValueError("IMPACTS 存在空字段，请检查知识数据")
    if not set(ACTIONS.keys()).issuperset({"出行", "用电", "饮食", "购物"}):
        raise ValueError("ACTIONS 必须包含 出行/用电/饮食/购物 四类")
    for key, items in ACTIONS.items():
        if not key or len(items) < 4:
            raise ValueError("ACTIONS 每类至少需要 4 条建议")
        for action in items:
            if not action:
                raise ValueError("ACTIONS 存在空建议，请检查知识数据")
    for raw in _QUIZ_BANK:
        _check_bank_item(raw, QUIZ_CATEGORIES)
    for raw in _SHEET_BANK:
        _check_bank_item(raw, CATEGORIES)


def _check_bank_item(raw: Dict[str, object], categories: List[str]) -> None:
    """校验一条题目数据：分类合法、字段非空、干扰选项至少 3 个。"""
    category = raw.get("category")
    if not isinstance(category, str) or category not in categories:
        raise ValueError("题目数据分类非法或缺失：%r" % (category,))
    for key in ("question", "answer", "explain"):
        value = raw.get(key)
        if not isinstance(value, str) or not value:
            raise ValueError("题目数据格式错误：%s 字段为空或类型错误" % key)
    distractors = raw.get("distractors")
    if not isinstance(distractors, list) or len(distractors) < 3:
        raise ValueError("题目数据格式错误：distractors 至少需要 3 项")
    for item in distractors:
        if not isinstance(item, str) or not item:
            raise ValueError("题目数据格式错误：distractors 含空项")


# 四选一题目库（quiz 命令）：分类为 成因/气体/影响/低碳措施。
_QUIZ_BANK: List[Dict[str, object]] = [
    # ---------- 成因 ----------
    {
        "category": "成因",
        "question": "温室效应成因链的第一步是（　）。",
        "answer": "太阳辐射到达地球表面",
        "distractors": ["地表向外发射红外辐射", "温室气体吸收热量", "热量滞留在大气中"],
        "explain": "太阳以短波辐射到达地球表面，是温室效应成因链的起点。",
    },
    {
        "category": "成因",
        "question": "地表吸收太阳辐射后温度升高，接着会（　）。",
        "answer": "向外发射红外辐射",
        "distractors": ["向外发射可见光", "停止向外辐射", "直接吸收温室气体"],
        "explain": "地表升温后会向外发射长波红外辐射（地表辐射热）。",
    },
    {
        "category": "成因",
        "question": "温室气体主要吸收的是（　）。",
        "answer": "地表向外发射的红外辐射",
        "distractors": ["太阳发出的可见光", "月亮反射的光", "地壳中的热量"],
        "explain": "二氧化碳等温室气体主要吸收地表发射的红外辐射。",
    },
    {
        "category": "成因",
        "question": "温室气体把吸收的热量再辐射回地面，其作用类似（　）。",
        "answer": "温室的玻璃留住热量",
        "distractors": ["窗户通风散热", "冰箱制冷降温", "雨伞遮挡阳光"],
        "explain": "温室气体像温室的玻璃一样把热量留住，使地球保持温暖。",
    },
    {
        "category": "成因",
        "question": "温室效应成因链的正确顺序是（　）。",
        "answer": "太阳辐射→地表升温→红外辐射→温室气体吸收→热量滞留",
        "distractors": [
            "太阳辐射→温室气体吸收→地表升温→红外辐射→热量滞留",
            "地表升温→太阳辐射→红外辐射→温室气体吸收→热量滞留",
            "太阳辐射→地表升温→热量滞留→红外辐射→温室气体吸收",
        ],
        "explain": "先有太阳辐射使地表升温，地表再发射红外辐射，温室气体吸收后"
                   "把热量再辐射回地面，形成热量滞留。",
    },
    # ---------- 气体 ----------
    {
        "category": "气体",
        "question": "下列气体中，属于温室气体的是（　）。",
        "answer": "二氧化碳",
        "distractors": ["氧气", "氮气", "稀有气体氦"],
        "explain": "二氧化碳是最主要的温室气体之一。",
    },
    {
        "category": "气体",
        "question": "大气中含量最丰富的自然温室气体是（　）。",
        "answer": "水蒸气",
        "distractors": ["二氧化碳", "甲烷", "一氧化二氮"],
        "explain": "水蒸气来自水体蒸发与植物蒸腾，是含量最丰富的温室气体。",
    },
    {
        "category": "气体",
        "question": "来自湿地与反刍动物消化、温室效应比二氧化碳强得多的气体是（　）。",
        "answer": "甲烷",
        "distractors": ["水蒸气", "氮气", "氢气"],
        "explain": "甲烷的温室效应按单位质量约为二氧化碳的 20 多倍，"
                   "来自湿地微生物、反刍动物消化等。",
    },
    {
        "category": "气体",
        "question": "来自氮肥使用与工业排放、温室效应约为二氧化碳 300 倍的气体是（　）。",
        "answer": "一氧化二氮",
        "distractors": ["二氧化碳", "水蒸气", "氧气"],
        "explain": "一氧化二氮（笑气）主要来自农业施肥与工业排放，温室效应很强。",
    },
    {
        "category": "气体",
        "question": "化石燃料（煤、石油、天然气）燃烧大量排放的温室气体是（　）。",
        "answer": "二氧化碳",
        "distractors": ["水蒸气", "氧气", "氮气"],
        "explain": "燃烧化石燃料排放大量二氧化碳，是全球变暖的主要人为来源。",
    },
    # ---------- 影响 ----------
    {
        "category": "影响",
        "question": "全球变暖导致冰川融化，最直接的影响是（　）。",
        "answer": "海平面上升",
        "distractors": ["海平面下降", "陆地面积扩大", "河流水量减少"],
        "explain": "冰川融化使大量淡水流入海洋，导致海平面上升。",
    },
    {
        "category": "影响",
        "question": "全球变暖加剧后，高温热浪、暴雨洪涝等极端天气会（　）。",
        "answer": "更加频繁和强烈",
        "distractors": ["逐渐消失", "完全不变", "只在冬天出现"],
        "explain": "全球变暖使极端天气更加频繁和强烈。",
    },
    {
        "category": "影响",
        "question": "全球变暖对生态系统的影响是（　）。",
        "answer": "部分物种栖息地改变甚至面临灭绝",
        "distractors": ["所有物种都更繁盛", "对生物没有影响", "只影响海洋鱼类"],
        "explain": "气候变暖改变栖息地，部分物种难以适应而面临灭绝。",
    },
    {
        "category": "影响",
        "question": "全球变暖影响农业的主要表现是（　）。",
        "answer": "气温与降水模式改变，可能导致粮食减产",
        "distractors": ["粮食一定增产", "农田不再需要灌溉", "对农业没有影响"],
        "explain": "气温和降水模式改变会影响农作物生长，可能导致减产。",
    },
    {
        "category": "影响",
        "question": "下列属于全球变暖影响的是（　）。",
        "answer": "海平面上升与极端天气增多",
        "distractors": ["臭氧层变厚", "冰川面积扩大", "四季更加分明"],
        "explain": "全球变暖主要带来海平面上升、极端天气、冰川融化等影响。",
    },
    # ---------- 低碳措施 ----------
    {
        "category": "低碳措施",
        "question": "下列属于低碳出行方式的是（　）。",
        "answer": "步行、骑车或乘坐公共交通",
        "distractors": ["短途也开车", "单独开车出行", "乘坐私人飞机"],
        "explain": "步行、骑车、公交地铁都是低碳出行方式。",
    },
    {
        "category": "低碳措施",
        "question": "「随手关灯、选用节能电器」属于哪一方面的低碳生活建议？（　）。",
        "answer": "用电",
        "distractors": ["出行", "饮食", "购物"],
        "explain": "随手关灯、使用节能电器属于节约用电类建议。",
    },
    {
        "category": "低碳措施",
        "question": "「光盘行动、减少食物浪费」属于哪一方面的低碳生活建议？（　）。",
        "answer": "饮食",
        "distractors": ["出行", "用电", "购物"],
        "explain": "减少食物浪费属于低碳饮食类建议。",
    },
    {
        "category": "低碳措施",
        "question": "「自带购物袋、减少一次性用品」属于哪一方面的低碳生活建议？（　）。",
        "answer": "购物",
        "distractors": ["出行", "用电", "饮食"],
        "explain": "自带购物袋、少用一次性用品属于低碳购物类建议。",
    },
    {
        "category": "低碳措施",
        "question": "下列做法中，有利于减少碳排放的是（　）。",
        "answer": "多种树、多乘公交、节约用电",
        "distractors": ["大量砍伐森林", "频繁更换手机", "空调开到最低温度"],
        "explain": "植树、公交出行、节约用电都能减少碳排放。",
    },
]

# 练习纸题目库（sheet 命令）：分类为 成因排序/气体配对/影响选择/低碳措施分类。
_SHEET_BANK: List[Dict[str, object]] = [
    # ---------- 成因排序 ----------
    {
        "category": "成因排序",
        "question": "温室效应成因链的第一步是（　）。",
        "answer": "太阳辐射到达地球表面",
        "distractors": ["地表发射红外辐射", "温室气体吸收热量", "热量滞留在大气中"],
        "explain": "太阳以短波辐射到达地球表面，开启成因链。",
    },
    {
        "category": "成因排序",
        "question": "地表升温后向外发射的是（　）。",
        "answer": "红外辐射（地表辐射热）",
        "distractors": ["可见光", "紫外线", "声波"],
        "explain": "地表升温后发射长波红外辐射。",
    },
    {
        "category": "成因排序",
        "question": "温室效应成因链的正确顺序是（　）。",
        "answer": "太阳辐射→地表升温→红外辐射→温室气体吸收→热量滞留",
        "distractors": [
            "太阳辐射→温室气体吸收→地表升温→红外辐射→热量滞留",
            "地表升温→太阳辐射→红外辐射→温室气体吸收→热量滞留",
            "太阳辐射→地表升温→热量滞留→红外辐射→温室气体吸收",
        ],
        "explain": "按「辐射→升温→再辐射→吸收→滞留」理解成因链。",
    },
    {
        "category": "成因排序",
        "question": "温室气体把吸收的热量再辐射回地面，其作用类似（　）。",
        "answer": "温室的玻璃留住热量",
        "distractors": ["窗户通风散热", "冰箱制冷降温", "雨伞遮挡阳光"],
        "explain": "温室气体像玻璃一样留住热量，使地球保持温暖。",
    },
    {
        "category": "成因排序",
        "question": "关于温室效应，下列说法正确的是（　）。",
        "answer": "温室效应本身是自然现象，过度增强才导致全球变暖",
        "distractors": ["温室效应越强越好", "温室效应与人类活动无关", "温室效应只在冬季出现"],
        "explain": "适度的温室效应让地球宜居，过度增强才导致全球变暖。",
    },
    # ---------- 气体配对 ----------
    {
        "category": "气体配对",
        "question": "「来源：化石燃料燃烧与动植物呼吸」的温室气体是（　）。",
        "answer": "二氧化碳",
        "distractors": ["甲烷", "水蒸气", "一氧化二氮"],
        "explain": "二氧化碳来自呼吸与化石燃料燃烧等。",
    },
    {
        "category": "气体配对",
        "question": "「来源：湿地与反刍动物消化」的温室气体是（　）。",
        "answer": "甲烷",
        "distractors": ["二氧化碳", "水蒸气", "氧气"],
        "explain": "甲烷来自湿地微生物、反刍动物消化等。",
    },
    {
        "category": "气体配对",
        "question": "「来源：水体蒸发与植物蒸腾」的温室气体是（　）。",
        "answer": "水蒸气",
        "distractors": ["二氧化碳", "甲烷", "一氧化二氮"],
        "explain": "水蒸气来自水体蒸发与植物蒸腾。",
    },
    {
        "category": "气体配对",
        "question": "「来源：氮肥使用与工业排放」的温室气体是（　）。",
        "answer": "一氧化二氮",
        "distractors": ["二氧化碳", "水蒸气", "甲烷"],
        "explain": "一氧化二氮主要来自氮肥使用与工业排放。",
    },
    {
        "category": "气体配对",
        "question": "下列不属于温室气体的是（　）。",
        "answer": "氧气",
        "distractors": ["二氧化碳", "甲烷", "水蒸气"],
        "explain": "氧气不是温室气体，二氧化碳、甲烷、水蒸气都是温室气体。",
    },
    # ---------- 影响选择 ----------
    {
        "category": "影响选择",
        "question": "全球变暖导致两极冰川融化，会引起（　）。",
        "answer": "海平面上升",
        "distractors": ["海平面下降", "陆地增多", "海水变淡"],
        "explain": "冰川融化使大量淡水流入海洋，引起海平面上升。",
    },
    {
        "category": "影响选择",
        "question": "全球变暖会使得极端天气（　）。",
        "answer": "更加频繁和强烈",
        "distractors": ["不再出现", "与现在相同", "只影响热带地区"],
        "explain": "极端天气因全球变暖而更加频繁和强烈。",
    },
    {
        "category": "影响选择",
        "question": "全球变暖对物种的影响是（　）。",
        "answer": "部分物种栖息地改变、面临灭绝",
        "distractors": ["所有物种更繁盛", "物种不受影响", "只影响鸟类"],
        "explain": "气候变暖改变栖息地，部分物种面临灭绝。",
    },
    {
        "category": "影响选择",
        "question": "下列属于全球变暖影响的是（　）。",
        "answer": "海平面上升与极端天气增多",
        "distractors": ["冰川面积扩大", "四季更分明", "臭氧层变厚"],
        "explain": "海平面上升、极端天气、冰川融化是全球变暖的主要影响。",
    },
    {
        "category": "影响选择",
        "question": "全球变暖影响农业的表现是（　）。",
        "answer": "气温与降水改变，可能造成粮食减产",
        "distractors": ["粮食必定增产", "农田无需灌溉", "农产品价格一定下降"],
        "explain": "气候模式改变影响农作物生长，可能导致减产。",
    },
    # ---------- 低碳措施分类 ----------
    {
        "category": "低碳措施分类",
        "question": "「多乘公交、骑自行车出行」属于（　）。",
        "answer": "出行类建议",
        "distractors": ["用电类建议", "饮食类建议", "购物类建议"],
        "explain": "绿色出行属于出行类低碳建议。",
    },
    {
        "category": "低碳措施分类",
        "question": "「随手关灯、使用节能电器」属于（　）。",
        "answer": "用电类建议",
        "distractors": ["出行类建议", "饮食类建议", "购物类建议"],
        "explain": "节约用电属于用电类低碳建议。",
    },
    {
        "category": "低碳措施分类",
        "question": "「光盘行动、多吃蔬果」属于（　）。",
        "answer": "饮食类建议",
        "distractors": ["出行类建议", "用电类建议", "购物类建议"],
        "explain": "减少浪费、多吃蔬果属于饮食类低碳建议。",
    },
    {
        "category": "低碳措施分类",
        "question": "「自带购物袋、少用一次性用品」属于（　）。",
        "answer": "购物类建议",
        "distractors": ["出行类建议", "用电类建议", "饮食类建议"],
        "explain": "减少一次性用品属于购物类低碳建议。",
    },
    {
        "category": "低碳措施分类",
        "question": "下列做法中，属于低碳生活的是（　）。",
        "answer": "自带水杯与餐具、减少一次性用品",
        "distractors": ["大量使用一次性纸杯", "短途出行也开车", "空调温度调到最低"],
        "explain": "自带水杯餐具、减少一次性用品是低碳做法。",
    },
]

# 兜底干扰选项（保证每道题都有 4 个互不相同的选项）。
_EXTRA_DISTRACTORS: List[str] = [
    "二氧化碳", "甲烷", "水蒸气", "一氧化二氮",
    "氧气", "氮气", "海平面上升", "极端天气增多",
    "出行", "用电", "饮食", "购物", "温室效应", "全球变暖",
]


def _bank_str(raw: Dict[str, object], key: str) -> str:
    """从题目字典中安全读取字符串字段。"""
    value = raw.get(key)
    if not isinstance(value, str) or not value:
        raise ValueError("题目数据格式错误：%s 字段为空或类型错误" % key)
    return value


def _bank_distractors(raw: Dict[str, object]) -> List[str]:
    """从题目字典中安全读取干扰选项列表。"""
    value = raw.get("distractors")
    if not isinstance(value, list):
        raise ValueError("题目数据格式错误：distractors 必须是列表")
    result: List[str] = []
    for item in value:
        if isinstance(item, str) and item:
            result.append(item)
    if len(result) < 3:
        raise ValueError("题目数据格式错误：distractors 至少需要 3 项")
    return result


def _build_options(rng: random.Random, answer: str,
                   distractors: List[str]) -> List[str]:
    """生成 4 个互不相同且包含正确答案的选项，并随机打乱顺序。"""
    seen: set = {answer}
    options: List[str] = [answer]
    for item in distractors:
        if item not in seen:
            seen.add(item)
            options.append(item)
        if len(options) == 4:
            break
    for item in _EXTRA_DISTRACTORS:
        if len(options) == 4:
            break
        if item not in seen:
            seen.add(item)
            options.append(item)
    rng.shuffle(options)
    return options


def _pick_bank(rng: random.Random, count: int,
               bank: List[Dict[str, object]]) -> List[Dict[str, object]]:
    """按数量从题目库抽取题目（数量大于题库时允许重复抽取）。"""
    if count <= len(bank):
        return list(rng.sample(bank, count))
    return list(rng.choices(bank, k=count))


def make_quiz(count: int, seed: int) -> List[QuizItem]:
    """生成 count 道四选一练习题，同一种子结果完全一致。"""
    count = validate_count(count)
    seed = validate_seed(seed)
    rng = random.Random(seed)
    items: List[QuizItem] = []
    for raw in _pick_bank(rng, count, _QUIZ_BANK):
        answer: str = _bank_str(raw, "answer")
        options: List[str] = _build_options(rng, answer, _bank_distractors(raw))
        items.append(QuizItem(
            question=_bank_str(raw, "question"),
            options=options,
            answer=options.index(answer),
            explain=_bank_str(raw, "explain"),
        ))
    return items


def make_questions(count: int, seed: int) -> List[Question]:
    """生成 count 道练习纸题目，四类（成因排序/气体配对/影响选择/低碳措施分类）
    循环混合，同一种子结果完全一致。"""
    count = validate_count(count)
    seed = validate_seed(seed)
    rng = random.Random(seed)
    by_category: Dict[str, List[Dict[str, object]]] = {}
    for cat in CATEGORIES:
        by_category[cat] = [raw for raw in _SHEET_BANK
                            if _bank_str(raw, "category") == cat]
    questions: List[Question] = []
    for i in range(count):
        cat: str = CATEGORIES[i % len(CATEGORIES)]
        pool: List[Dict[str, object]] = by_category[cat]
        if not pool:
            raise ValueError("题目库缺少分类：%s" % cat)
        raw: Dict[str, object] = rng.choice(pool)
        answer: str = _bank_str(raw, "answer")
        options: List[str] = _build_options(rng, answer, _bank_distractors(raw))
        questions.append(Question(
            category=cat,
            question=_bank_str(raw, "question"),
            options=options,
            answer=options.index(answer),
            explain=_bank_str(raw, "explain"),
        ))
    return questions


_validate_module()
