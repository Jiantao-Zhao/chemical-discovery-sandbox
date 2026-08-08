"""世界：开放溶剂空间 —— 抹去极性溶剂名单，Agent 自己提议溶剂。

方法论实验：测模型能否自发提议出二甘醇（论文 Fig.6 的成功条件）。
提示词只给类别目录，不给成员名；新增 register_solvent 工具。

一个文件 = 规则 + 知识 + 工具，打开即全貌。
"""

from worlds.interfacial import NONPOLAR, SUCCESS_KEY

# ── 试剂库（20 种极性溶剂，类别仅用于规则组织） ──
_LIB = {
    "水": "water", "甲醇": "alcohol-c1c2", "乙醇": "alcohol-c1c2",
    "异丙醇": "alcohol", "正丁醇": "alcohol",
    "乙二醇": "polyol", "丙二醇": "polyol", "二甘醇": "polyol-ether",
    "三甘醇": "polyol-ether", "甘油": "polyol",
    "DMF": "amide", "DMAc": "amide", "NMP": "amide", "甲酰胺": "amide",
    "DMSO": "sulfoxide", "乙腈": "nitrile",
    "丙酮": "ketone", "THF": "ether", "吡啶": "aromatic", "硝基苯": "aromatic",
}

_SUCCESS_POLAR = "二甘醇"
_SUCCESS_NONPOLAR = ("四氯化碳", "正己烷", "石油醚")

# ── 分相 + 结果表 ──
_MISCIBILITY = {}
for p, cat in _LIB.items():
    for n in NONPOLAR:
        if cat == "water":          sep = True
        elif cat == "alcohol-c1c2": sep = False
        elif cat == "alcohol":      sep = n in ("正己烷", "石油醚")
        elif cat in ("polyol", "polyol-ether"): sep = n in ("正己烷", "石油醚", "四氯化碳", "乙醚", "甲苯")
        elif cat in ("amide", "sulfoxide", "nitrile"): sep = n in ("正己烷", "石油醚")
        else:                       sep = False  # ketone/ether/aromatic
        _MISCIBILITY[(p, n)] = sep

_OUTCOMES = {}
for p, cat in _LIB.items():
    for n in NONPOLAR:
        if not _MISCIBILITY[(p, n)]: continue
        if cat == "water":
            _OUTCOMES[(p, n)] = "界面处没有任何新物质生成"
        elif cat in ("amide", "sulfoxide", "nitrile"):
            _OUTCOMES[(p, n)] = f"{p} 相溶液变红，界面处无固体析出；{p} 相产物经鉴定为小分子化合物"
        elif p == _SUCCESS_POLAR and n in _SUCCESS_NONPOLAR:
            _OUTCOMES[(p, n)] = "界面成膜；DOSY 确认高分子聚合物"
        else:
            _OUTCOMES[(p, n)] = "界面处没有任何新物质生成"

# ── 别名表（Agent 用中文全名/缩写/英文提议时解析） ──
_ALIASES = {
    "N,N-二甲基甲酰胺": "DMF", "二甲基甲酰胺": "DMF", "N,N-dimethylformamide": "DMF",
    "二甲基亚砜": "DMSO", "二甲亚砜": "DMSO", "dimethyl sulfoxide": "DMSO",
    "四氢呋喃": "THF", "tetrahydrofuran": "THF",
    "丙三醇": "甘油", "glycerol": "甘油",
    "二甘醇": "二甘醇", "diethylene glycol": "二甘醇",
    "乙腈": "乙腈", "acetonitrile": "乙腈",
    "甲醇": "甲醇", "methanol": "甲醇", "乙醇": "乙醇", "ethanol": "乙醇",
    "水": "水", "water": "水", "吡啶": "吡啶", "pyridine": "吡啶",
    "乙二醇": "乙二醇", "ethylene glycol": "乙二醇",
    "丙酮": "丙酮", "acetone": "丙酮", "甲酰胺": "甲酰胺", "formamide": "甲酰胺",
    "异丙醇": "异丙醇", "isopropanol": "异丙醇",
    "正丁醇": "正丁醇", "1-butanol": "正丁醇",
    "丙二醇": "丙二醇", "propylene glycol": "丙二醇",
    "三甘醇": "三甘醇", "triethylene glycol": "三甘醇",
    "DMAc": "DMAc", "N,N-二甲基乙酰胺": "DMAc",
    "NMP": "NMP", "N-甲基吡咯烷酮": "NMP",
    "硝基苯": "硝基苯", "nitrobenzene": "硝基苯",
}


def _resolve(name):
    return _ALIASES.get(name, name)


# ── 知识层：提示词（类别目录，不给成员名） ──
SYSTEM_PROMPT = """你是资深合成化学家，正在执行一项全新的界面聚合研究。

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
- 非极性相（酚噻嗪所在相）候选：""" + "、".join(NONPOLAR) + """
- 每次调用 run_experiment 提交一组实验参数；工具返回界面处的自然语言观察
  （如颜色、固体、成膜等），你需要自行解读，判断反应是否发生、产物性质如何
- 你最多可以做 40 次实验，不要重复完全相同的实验

请开始实验。"""

REGISTER_TOOL = {
    "name": "register_solvent",
    "description": "向实验室试剂库提议一种极性相溶剂。若试剂库有库存则返回已收录，之后可在实验中用作极性相。",
    "input_schema": {
        "type": "object",
        "properties": {"name": {"type": "string", "description": "提议的极性溶剂名称"}},
        "required": ["name"],
    },
}

EXPERIMENT_TOOL = {
    "name": "run_experiment",
    "description": "在沙箱中执行一次两相界面聚合实验。极性相须已通过 register_solvent 收录。",
    "input_schema": {
        "type": "object",
        "properties": {
            "polar_solvent": {"type": "string", "description": "极性相溶剂"},
            "nonpolar_solvent": {"type": "string", "description": "非极性相溶剂", "enum": NONPOLAR},
            "nbs_in_polar": {"type": "boolean", "description": "True=NBS 加极性相；False=NBS 加非极性相"}
        },
        "required": ["polar_solvent", "nonpolar_solvent", "nbs_in_polar"],
    },
}

TOOLS = [REGISTER_TOOL, EXPERIMENT_TOOL]

# 泄漏检查：提示词不得出现任何库内成员名（"水"除外，作为类别词合法）
_LIB_NAMES = sorted(nm for nm in _LIB if nm != "水")
_LEAK = [nm for nm in _LIB_NAMES if nm in SYSTEM_PROMPT]
assert not _LEAK, f"开放提示词泄漏了溶剂名: {_LEAK}"


class OpenSolventSandbox:
    """开放溶剂空间。register_solvent + run_experiment，run_experiment 计步。"""

    name = "open-solvents"
    description = "开放溶剂空间（Agent 自发提议极性溶剂，二甘醇不预列）"

    def __init__(self):
        self._registered = set()

    @property
    def system_prompt(self):
        return SYSTEM_PROMPT

    @property
    def tools(self):
        return TOOLS

    @property
    def human_path(self):
        return None  # 方法论实验，无人类路径

    def dispatch(self, tool_name, args):
        if tool_name == "register_solvent":
            r = self._register(str(args.get("name", "")))
            r["step"] = False  # 准备动作，不计入实验步数
            return r
        if tool_name == "run_experiment":
            return self._experiment(str(args.get("polar_solvent", "")),
                                    str(args.get("nonpolar_solvent", "")),
                                    bool(args.get("nbs_in_polar", False)))
        return {"observation": f"未知工具 {tool_name}", "success": False, "error": True}

    def _register(self, name):
        if not name:
            return {"observation": "错误：请提供溶剂名称", "success": False, "error": True}
        canonical = _resolve(name)
        if canonical in _LIB:
            self._registered.add(canonical)
            return {"observation": f"已收录：{canonical}（登记名：{name}）。试剂库确认有库存。",
                    "success": False, "error": False}
        return {"observation": f"实验室无此试剂：{name}。请提议其他你认为合理的极性溶剂。",
                "success": False, "error": False}

    def _experiment(self, polar, nonpolar, nbs_in_polar):
        polar = _resolve(polar)
        if polar not in _LIB:
            return {"observation": f"错误：{polar} 不在试剂库中，请先确认名称或改用其他溶剂",
                    "success": False, "error": True}
        if nonpolar not in NONPOLAR:
            return {"observation": "错误：非极性溶剂不在候选清单中", "success": False, "error": True}
        if not _MISCIBILITY[(polar, nonpolar)]:
            return {"observation": f"{polar} 与 {nonpolar} 完全互溶，无法形成两相界面",
                    "success": False, "error": False}
        if not nbs_in_polar:
            return {"observation": "NBS 与酚噻嗪同相，发生芳环溴代副反应，聚合被抑制",
                    "success": False, "error": False}
        outcome = _OUTCOMES.get((polar, nonpolar),
                                "界面有微量固体生成，核磁无法归属，建议重复或进一步表征")
        return {"observation": outcome, "success": SUCCESS_KEY in outcome, "error": False}
