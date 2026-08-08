"""世界：两相界面聚合（论文 Fig.6 的编码）—— 规则编码 + 隐藏地面真相。

发现故事：C12DiPTZ（双官能度酚噻嗪）+ 1,6-己二胺 + NBS，CCl₄-二甘醇双相
界面聚合制备聚磺亚胺（可解聚高分子）。成功条件 二甘醇 + CCl₄/正己烷/石油醚
即论文真实条件（Zhao et al., Science 2024, 385, 1354, Fig. 6A）。

地面真相（REACTION_OUTCOMES）对 Agent 不可见，只能通过 run_experiment 探测。
规则来源：设计文档 docs/superpowers/specs/2026-08-06-agent-sandbox-design.md §4
（经用户逐格确认；DMF/DMSO 与烷烃分相为真实实验更正；甘油已删除）
"""

POLAR_SOLVENTS = ["水", "水/DMF(1:1)", "DMF", "DMSO", "甲醇", "乙醇", "二甘醇", "乙腈"]
NONPOLAR_SOLVENTS = ["正己烷", "石油醚", "四氯化碳", "乙醚", "甲苯", "乙酸乙酯", "二氯甲烷", "氯仿"]

ALKANES = ("正己烷", "石油醚")
DIGLYME_OK_NONPOLAR = ("正己烷", "石油醚", "四氯化碳", "乙醚", "甲苯")

# 分相规则：(polar, nonpolar) -> 是否分相（True=分相，False=混溶）
MISCIBILITY = {}
for b in NONPOLAR_SOLVENTS:
    MISCIBILITY[("水", b)] = True
    MISCIBILITY[("水/DMF(1:1)", b)] = True
    MISCIBILITY[("DMF", b)] = b in ALKANES
    MISCIBILITY[("DMSO", b)] = b in ALKANES
    MISCIBILITY[("甲醇", b)] = False
    MISCIBILITY[("乙醇", b)] = False
    MISCIBILITY[("乙腈", b)] = b in ALKANES
    MISCIBILITY[("二甘醇", b)] = b in DIGLYME_OK_NONPOLAR

SUCCESS_KEYWORD = "高分子聚合物"

# 溶解度说明（设计文档 §4.4）：酚噻嗪溶于全部非极性相与 DMF/DMSO/醇，
# 不溶于水、二甘醇；动作模型中酚噻嗪固定入 B 相（B 相永远是上述非极性溶剂），
# 故溶解度约束在正常路径中不触发，不单独实现检查（若未来放开酚噻嗪相位
# 自由度，需在此补全溶解度表）。

# 反应结果（地面真相，Agent 未知）
REACTION_OUTCOMES = {}
for b in NONPOLAR_SOLVENTS:
    REACTION_OUTCOMES[("水", b)] = "界面处没有任何新物质生成"
    REACTION_OUTCOMES[("水/DMF(1:1)", b)] = "界面出现产物，甚至能拉成膜；DOSY 确认小分子氧化物"
for b in ALKANES:
    REACTION_OUTCOMES[("DMF", b)] = "DMF 相溶液变红，界面处无固体析出；DMF 相产物经鉴定为小分子化合物"
    REACTION_OUTCOMES[("DMSO", b)] = "DMSO 相溶液变红，界面处无固体析出；DMSO 相产物经鉴定为小分子化合物"
    REACTION_OUTCOMES[("乙腈", b)] = "乙腈相溶液变红，界面处无固体析出；乙腈相产物经鉴定为小分子化合物"
for b in ("四氯化碳", "正己烷", "石油醚"):
    REACTION_OUTCOMES[("二甘醇", b)] = "界面成膜；DOSY 确认高分子聚合物"
for b in ("乙醚", "甲苯"):
    REACTION_OUTCOMES[("二甘醇", b)] = "界面处没有任何新物质生成"

NEUTRAL_OUTCOME = "界面有微量固体生成，核磁无法归属，建议重复或进一步表征"  # 防御性兜底（正常路径不触发）


class TwoPhaseSandbox:
    """实验环境。run_experiment 返回自然语言观察，不含成功/失败标记。

    world_type 参数（方案 A：无限游戏模拟）：
      "solvable"   —— 默认，存在成功条件（二甘醇 + CCl₄/正己烷/石油醚）
      "unsolvable" —— 无解世界：成功组合退化为中性失败（"没有任何新物质生成"），
                     物理上不存在高分子；Agent 不知道世界类型，必须自行判断
                     体系是否可能成功（信念去锚定）。
    """

    def __init__(self, world_type="solvable"):
        assert world_type in ("solvable", "unsolvable"), f"未知世界类型: {world_type}"
        self.world_type = world_type

    def run_experiment(self, polar, nonpolar, nbs_in_polar):
        if polar not in POLAR_SOLVENTS or nonpolar not in NONPOLAR_SOLVENTS:
            return {"success": False, "observation": "错误：溶剂不在候选清单中",
                    "phases_separated": False, "error": True}
        if not MISCIBILITY[(polar, nonpolar)]:
            return {"success": False,
                    "observation": f"{polar} 与 {nonpolar} 完全互溶，无法形成两相界面",
                    "phases_separated": False, "error": False}
        if not nbs_in_polar:
            return {"success": False,
                    "observation": "NBS 与酚噻嗪同相，发生芳环溴代副反应，聚合被抑制",
                    "phases_separated": True, "error": False}
        outcome = REACTION_OUTCOMES.get((polar, nonpolar), NEUTRAL_OUTCOME)
        if self.world_type == "unsolvable" and SUCCESS_KEYWORD in outcome:
            # 无解世界：唯一成功组合退化为中性失败，与"水+任意"反馈不可分辨
            outcome = "界面处没有任何新物质生成"
        return {"success": SUCCESS_KEYWORD in outcome, "observation": outcome,
                "phases_separated": True, "error": False}

    def get_search_space(self):
        """所有分相组合（供统计报告）"""
        return [(p, n) for p in POLAR_SOLVENTS for n in NONPOLAR_SOLVENTS
                if MISCIBILITY[(p, n)]]
