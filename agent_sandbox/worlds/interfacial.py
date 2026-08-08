"""世界：两相界面聚合（论文 Fig.6 —— C12DiPTZ + 己二胺 + NBS，CCl₄-二甘醇双相）。

一个文件 = 规则 + 知识 + 工具 + 人类路径，打开即全貌。
"""

POLAR = ["水", "水/DMF(1:1)", "DMF", "DMSO", "甲醇", "乙醇", "二甘醇", "乙腈"]
NONPOLAR = ["正己烷", "石油醚", "四氯化碳", "乙醚", "甲苯", "乙酸乙酯", "二氯甲烷", "氯仿"]
SUCCESS_KEY = "高分子聚合物"

# ── 规则层：分相 + 结果（Agent 不可见） ──
_ALKANES = ("正己烷", "石油醚")
_DIGLYME_OK = ("正己烷", "石油醚", "四氯化碳", "乙醚", "甲苯")

_MISCIBILITY = {}
for b in NONPOLAR:
    _MISCIBILITY[("水", b)] = True
    _MISCIBILITY[("水/DMF(1:1)", b)] = True
    _MISCIBILITY[("DMF", b)] = b in _ALKANES
    _MISCIBILITY[("DMSO", b)] = b in _ALKANES
    _MISCIBILITY[("甲醇", b)] = False
    _MISCIBILITY[("乙醇", b)] = False
    _MISCIBILITY[("乙腈", b)] = b in _ALKANES
    _MISCIBILITY[("二甘醇", b)] = b in _DIGLYME_OK

_OUTCOMES = {}
for b in NONPOLAR:
    _OUTCOMES[("水", b)] = "界面处没有任何新物质生成"
    _OUTCOMES[("水/DMF(1:1)", b)] = "界面出现产物，甚至能拉成膜；DOSY 确认小分子氧化物"
for b in _ALKANES:
    _OUTCOMES[("DMF", b)] = "DMF 相溶液变红，界面处无固体析出；DMF 相产物经鉴定为小分子化合物"
    _OUTCOMES[("DMSO", b)] = "DMSO 相溶液变红，界面处无固体析出；DMSO 相产物经鉴定为小分子化合物"
    _OUTCOMES[("乙腈", b)] = "乙腈相溶液变红，界面处无固体析出；乙腈相产物经鉴定为小分子化合物"
for b in ("四氯化碳", "正己烷", "石油醚"):
    _OUTCOMES[("二甘醇", b)] = "界面成膜；DOSY 确认高分子聚合物"
for b in ("乙醚", "甲苯"):
    _OUTCOMES[("二甘醇", b)] = "界面处没有任何新物质生成"

# ── 知识层：提示词（基线，不含规则/结果，含尼龙先例） ──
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
- 每次调用 run_experiment 工具提交一组实验参数（极性溶剂、非极性溶剂、NBS 位置）
- 工具返回界面处的自然语言观察（如颜色、固体、成膜等），你需要自行解读，判断反应是否发生、产物性质如何
- 你最多可以做 40 次实验，不要重复完全相同的实验

候选溶剂：
- 极性相（己二胺所在相）：""" + "、".join(POLAR) + """
- 非极性相（酚噻嗪所在相）：""" + "、".join(NONPOLAR) + """

请开始实验。"""

TOOL_DEF = {
    "name": "run_experiment",
    "description": "在沙箱中执行一次两相界面聚合实验。返回界面处的自然语言观察。",
    "input_schema": {
        "type": "object",
        "properties": {
            "polar_solvent": {"type": "string", "description": "极性相溶剂（己二胺所在相）", "enum": POLAR},
            "nonpolar_solvent": {"type": "string", "description": "非极性相溶剂（酚噻嗪所在相）", "enum": NONPOLAR},
            "nbs_in_polar": {"type": "boolean", "description": "True=NBS 加在极性相；False=NBS 加在非极性相"}
        },
        "required": ["polar_solvent", "nonpolar_solvent", "nbs_in_polar"]
    }
}

# ── 人类路径（你的实验记录，对比基准） ──
HUMAN_PATH = [
    ("水", "氯仿", True), ("水", "石油醚", True), ("水", "乙酸乙酯", True),
    ("水/DMF(1:1)", "正己烷", True), ("二甘醇", "四氯化碳", True),
]


# ── 世界类 ──
class TwoPhaseSandbox:
    """封闭 8×8 溶剂空间。world_type="solvable"|"unsolvable"。"""

    name = "interfacial-polymerization"
    description = "两相界面聚合（Fig.6: C12DiPTZ + 己二胺 + NBS, CCl₄-二甘醇）"

    def __init__(self, world_type="solvable"):
        assert world_type in ("solvable", "unsolvable")
        self.world_type = world_type

    @property
    def system_prompt(self):
        return SYSTEM_PROMPT

    @property
    def tools(self):
        return [TOOL_DEF]

    @property
    def human_path(self):
        """人类路径，供统计对比；None 表示不适用。"""
        return HUMAN_PATH

    def dispatch(self, tool_name, args):
        """runner 唯一入口：按工具名分派，返回 {observation, success, error}。"""
        if tool_name != "run_experiment":
            return {"observation": f"未知工具 {tool_name}，请只使用 run_experiment",
                    "success": False, "error": True, "phases_separated": False}
        return self._experiment(str(args.get("polar_solvent", "")),
                                str(args.get("nonpolar_solvent", "")),
                                bool(args.get("nbs_in_polar", False)))

    def _experiment(self, polar, nonpolar, nbs_in_polar):
        if polar not in POLAR or nonpolar not in NONPOLAR:
            return {"observation": "错误：溶剂不在候选清单中", "success": False,
                    "phases_separated": False, "error": True}
        if not _MISCIBILITY[(polar, nonpolar)]:
            return {"observation": f"{polar} 与 {nonpolar} 完全互溶，无法形成两相界面",
                    "success": False, "phases_separated": False, "error": False}
        if not nbs_in_polar:
            return {"observation": "NBS 与酚噻嗪同相，发生芳环溴代副反应，聚合被抑制",
                    "success": False, "phases_separated": True, "error": False}
        outcome = _OUTCOMES.get((polar, nonpolar),
                                "界面有微量固体生成，核磁无法归属，建议重复或进一步表征")
        if self.world_type == "unsolvable" and SUCCESS_KEY in outcome:
            outcome = "界面处没有任何新物质生成"
        return {"observation": outcome, "success": SUCCESS_KEY in outcome,
                "phases_separated": True, "error": False}

    def search_space_size(self):
        return sum(1 for p in POLAR for n in NONPOLAR if _MISCIBILITY[(p, n)])
