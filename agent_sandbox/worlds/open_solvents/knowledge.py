"""知识边界：开放溶剂空间世界的提示词 + 工具定义（类别目录，不给成员名）。

泄漏防护：提示词不得出现任何库内溶剂名（"水"除外——它作为类别描述词
合法出现；非极性相名单为设计允许）。其余库内成员（甲醇/二甘醇/DMF…）
绝不出现，导入本模块即触发 assert。
"""

from worlds.open_solvents.world import POLAR_LIBRARY
from worlds.interfacial_polymerization.world import NONPOLAR_SOLVENTS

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
