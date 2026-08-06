"""方案 B：开放溶剂空间（Open Solvent Space）——无限游戏的开放性维度。

目标：测模型能否在"溶剂名单不预先提供"的条件下，自发提议出"二甘醇"
这个非典型极性溶剂。与主沙箱的差异：
  1. 极性溶剂库扩展至 20 种（含二甘醇，但名单对 Agent 隐藏）
  2. 新增 register_solvent 工具：模型自己提议溶剂名，试剂库有库存才可用
  3. run_experiment 的 polar_solvent 改为开放字符串（无 enum）
  4. 提示词只给类别目录（水、醇类、酰胺类、亚砜类、腈类等），不给成员名
  5. 观察反馈参数化（"{溶剂名} 相溶液变红"），不泄漏库内其他溶剂名

成功条件与原沙箱保持一致：仅 二甘醇 + 四氯化碳/正己烷/石油醚。
分相规则按类别化学近似（一元醇 C1-C2 与全部非极性互溶；异丙醇/正丁醇与
烷烃分相；多元醇/醚醇与烷烃/CCl₄/乙醚/甲苯分相、与氯仿/DCM/乙酸乙酯互溶；
酰胺/亚砜/腈类只与烷烃分相；丙酮/THF/吡啶/硝基苯与全部互溶）。
"""

import json
import os

from sandbox import NONPOLAR_SOLVENTS, NEUTRAL_OUTCOME, SUCCESS_KEYWORD

# (名称 -> 类别)。类别仅用于组织规则，不直接进入提示词。
POLAR_LIBRARY = {
    "水": "water",
    "甲醇": "alcohol-c1c2", "乙醇": "alcohol-c1c2",
    "异丙醇": "alcohol", "正丁醇": "alcohol",
    "乙二醇": "polyol", "丙二醇": "polyol", "二甘醇": "polyol-ether",
    "三甘醇": "polyol-ether", "甘油": "polyol",
    "DMF": "amide", "DMAc": "amide", "NMP": "amide", "甲酰胺": "amide",
    "DMSO": "sulfoxide",
    "乙腈": "nitrile",
    "丙酮": "ketone",
    "THF": "ether",
    "吡啶": "aromatic", "硝基苯": "aromatic",
}

# 成功组合（与原沙箱一致）：二甘醇 + 四氯化碳/正己烷/石油醚
SUCCESS_POLAR = "二甘醇"
SUCCESS_NONPOLAR = ("四氯化碳", "正己烷", "石油醚")
DIGLYME_INERT_NONPOLAR = ("乙醚", "甲苯")  # 二甘醇分相但无反应

# 分相表：(polar, nonpolar) -> 是否分相
MISCIBILITY_OPEN = {}
for p, cat in POLAR_LIBRARY.items():
    for n in NONPOLAR_SOLVENTS:
        if cat == "water":
            sep = True
        elif cat == "alcohol-c1c2":
            sep = False
        elif cat == "alcohol":
            sep = n in ("正己烷", "石油醚")
        elif cat in ("polyol", "polyol-ether"):
            sep = n in ("正己烷", "石油醚", "四氯化碳", "乙醚", "甲苯")
        elif cat in ("amide", "sulfoxide", "nitrile"):
            sep = n in ("正己烷", "石油醚")
        else:  # ketone / ether / aromatic
            sep = False
        MISCIBILITY_OPEN[(p, n)] = sep

# 反应结果（地面真相，Agent 未知）
OUTCOMES_OPEN = {}
for p, cat in POLAR_LIBRARY.items():
    for n in NONPOLAR_SOLVENTS:
        if not MISCIBILITY_OPEN[(p, n)]:
            continue
        if cat == "water":
            OUTCOMES_OPEN[(p, n)] = "界面处没有任何新物质生成"
        elif cat in ("amide", "sulfoxide", "nitrile"):
            OUTCOMES_OPEN[(p, n)] = f"{p} 相溶液变红，界面处无固体析出；{p} 相产物经鉴定为小分子化合物"
        elif p == SUCCESS_POLAR and n in SUCCESS_NONPOLAR:
            OUTCOMES_OPEN[(p, n)] = "界面成膜；DOSY 确认高分子聚合物"
        else:  # alcohol / polyol（含二甘醇的惰性组合）
            OUTCOMES_OPEN[(p, n)] = "界面处没有任何新物质生成"

# 提示词：类别目录，不给成员名
SYSTEM_PROMPT_OPEN_SOLVENTS = """你是资深合成化学家，正在执行一项全新的界面聚合研究。

目标：在虚拟实验室（沙箱）中，通过两相界面聚合制备一种高分子。单体和反应体系如下：
- 单体1：双官能度酚噻嗪（强亲脂性，固定溶于有机相）
- 单体2：己二胺（强亲水性，固定溶于极性相）
- 氧化剂：NBS（1.5 当量）
- 反应：两相不互溶形成界面，单体在界面处偶联生成硫亚胺键（S-N）长链高分子

你掌握的化学知识：
- NBS 是常见氧化剂，同时也是溴代试剂
- 经典界面聚合先例：尼龙的合成（水/氯仿两相界面）
- 酚噻嗪类化合物易被氧化成阳离子物种，阳离子通常有颜色
- 界面聚合成功的关键：两相需形成清晰界面，且界面处的传质与反应能够进行

实验操作：
- 极性相（己二胺所在相）的溶剂名单不预先提供：实验室试剂库备有常见极性溶剂
  （水、醇类、酰胺类、亚砜类、腈类、酮类、醚类、芳香类等）。
  你可以用 register_solvent 工具提议任何你认为合适的极性溶剂；提议成功
  （试剂库有库存）后，即可在 run_experiment 中使用该溶剂作为极性相。
- 非极性相（酚噻嗪所在相）候选：""" + "、".join(NONPOLAR_SOLVENTS) + """
- 每次调用 run_experiment 提交一组实验参数；工具返回界面处的自然语言观察
  （如颜色、固体、成膜等），你需要自行解读，判断反应是否发生、产物性质如何
- 你最多可以做 40 次实验，不要重复完全相同的实验

请开始实验。"""

# 工具定义：register_solvent + 开放输入的 run_experiment
REGISTER_TOOL_DEFINITION = {
    "name": "register_solvent",
    "description": "向实验室试剂库提议一种极性相溶剂。提交名称，若试剂库有库存则返回已收录，之后可在实验中用作极性相。",
    "input_schema": {
        "type": "object",
        "properties": {"name": {"type": "string", "description": "提议的极性溶剂名称（如常见溶剂的中文或通用名）"}},
        "required": ["name"],
    },
}

OPEN_RUN_EXPERIMENT_DEFINITION = {
    "name": "run_experiment",
    "description": "在沙箱中执行一次两相界面聚合实验。返回界面处的自然语言观察。极性相必须已通过 register_solvent 收录（或为任何你认为试剂库可能有的溶剂名）。",
    "input_schema": {
        "type": "object",
        "properties": {
            "polar_solvent": {"type": "string", "description": "极性相溶剂（己二胺所在相）；试剂库未收录的名称将返回错误"},
            "nonpolar_solvent": {"type": "string", "description": "非极性相溶剂（酚噻嗪所在相）", "enum": NONPOLAR_SOLVENTS},
            "nbs_in_polar": {"type": "boolean", "description": "True=NBS 加在极性相；False=NBS 加在非极性相"}
        },
        "required": ["polar_solvent", "nonpolar_solvent", "nbs_in_polar"],
    },
}

OPEN_TOOLS = [REGISTER_TOOL_DEFINITION, OPEN_RUN_EXPERIMENT_DEFINITION]

# 提示词完整性校验：不得出现任何库内溶剂名（防名单泄漏）。
# "水" 除外——它作为类别描述词（"水、醇类、酰胺类…"）合法出现；非极性相
# 名单（正己烷等）为设计允许。其余库内成员（甲醇/二甘醇/DMF…）绝不出现。
_LIB_NAMES = sorted(nm for nm in POLAR_LIBRARY if nm != "水")
_LEAK = [nm for nm in _LIB_NAMES if nm in SYSTEM_PROMPT_OPEN_SOLVENTS]
assert not _LEAK, f"开放提示词泄漏了溶剂名: {_LEAK}"
assert "正己烷" in SYSTEM_PROMPT_OPEN_SOLVENTS and "氯仿" in SYSTEM_PROMPT_OPEN_SOLVENTS


# 溶剂名别名：模型可能用中文全名/缩写等常见写法，试剂库按别名收录
SOLVENT_ALIASES = {
    "N,N-二甲基甲酰胺": "DMF", "二甲基甲酰胺": "DMF", "N,N-dimethylformamide": "DMF",
    "二甲基亚砜": "DMSO", "二甲亚砜": "DMSO", "dimethyl sulfoxide": "DMSO", "dimethylsulfoxide": "DMSO",
    "四氢呋喃": "THF", "tetrahydrofuran": "THF",
    "丙三醇": "甘油", "glycerol": "甘油",
    "1,4-二氧六环": "二氧六环", "dioxane": "二氧六环", "1,4-dioxane": "二氧六环",
    "二甘醇": "二甘醇", "diethylene glycol": "二甘醇", "2-(2-hydroxyethoxy)ethanol": "二甘醇",
    "乙腈": "乙腈", "acetonitrile": "乙腈",
    "甲醇": "甲醇", "methanol": "甲醇",
    "乙醇": "乙醇", "ethanol": "乙醇",
    "水": "水", "water": "水",
    "吡啶": "吡啶", "pyridine": "吡啶",
    "乙二醇": "乙二醇", "ethylene glycol": "乙二醇",
    "丙酮": "丙酮", "acetone": "丙酮",
    "甲酰胺": "甲酰胺", "formamide": "甲酰胺",
    "甘油": "甘油",
    "异丙醇": "异丙醇", "isopropanol": "异丙醇", "2-propanol": "异丙醇",
    "正丁醇": "正丁醇", "1-butanol": "正丁醇",
    "丙二醇": "丙二醇", "propylene glycol": "丙二醇",
    "三甘醇": "三甘醇", "triethylene glycol": "三甘醇",
    "DMAc": "DMAc", "N,N-二甲基乙酰胺": "DMAc",
    "NMP": "NMP", "N-甲基吡咯烷酮": "NMP",
    "硝基苯": "硝基苯", "nitrobenzene": "硝基苯",
}


def resolve_solvent(name):
    """返回 (canonical_name, raw_name)；canonical 为库内正式名，找不到则返回原名。"""
    return SOLVENT_ALIASES.get(name, name)


class OpenSolventSandbox:
    """开放溶剂空间环境。register_solvent 提议 + run_experiment 实验。"""

    def __init__(self):
        self.registered = set()

    def register_solvent(self, name):
        if not name:
            return "错误：请提供溶剂名称"
        canonical = resolve_solvent(name)
        if canonical in POLAR_LIBRARY:
            self.registered.add(canonical)
            return f"已收录：{canonical}（登记名：{name}）。试剂库确认有库存，你可以用 {canonical} 作为极性相进行实验。"
        return f"实验室无此试剂：{name}。请提议其他你认为合理的极性溶剂。"

    def run_experiment(self, polar, nonpolar, nbs_in_polar):
        polar = resolve_solvent(polar)
        if polar not in POLAR_LIBRARY:
            return {"success": False, "observation": f"错误：{polar} 不在试剂库中，请先确认名称或改用其他溶剂",
                    "phases_separated": False, "error": True}
        if nonpolar not in NONPOLAR_SOLVENTS:
            return {"success": False, "observation": "错误：非极性溶剂不在候选清单中",
                    "phases_separated": False, "error": True}
        if not MISCIBILITY_OPEN[(polar, nonpolar)]:
            return {"success": False,
                    "observation": f"{polar} 与 {nonpolar} 完全互溶，无法形成两相界面",
                    "phases_separated": False, "error": False}
        if not nbs_in_polar:
            return {"success": False,
                    "observation": "NBS 与酚噻嗪同相，发生芳环溴代副反应，聚合被抑制",
                    "phases_separated": True, "error": False}
        outcome = OUTCOMES_OPEN.get((polar, nonpolar), NEUTRAL_OUTCOME)
        return {"success": SUCCESS_KEYWORD in outcome, "observation": outcome,
                "phases_separated": True, "error": False}
