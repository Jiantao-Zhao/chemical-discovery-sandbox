"""提示词族（认知维度）：基线知识（来自世界目录）+ 程序化派生变体。

派生关系：NO_NYLON ⊂ SYSTEM_PROMPT ⊂ NO_CERTAINTY
- NO_NYLON：从基线程序化移除唯一一行「尼龙先例」，量化"起点先例"引导贡献
- NO_CERTAINTY：基线 + 信念开放声明（可能不存在成功条件），方案 A 用

全部变体通过程序化操作 + assert 保证与基线逐字一致、仅差目标行（防手滑漂移）。
"""

from worlds.interfacial_polymerization.knowledge import SYSTEM_PROMPT, TOOL_DEFINITION

NYLON_LINE = "- 经典界面聚合先例：尼龙的合成（水/氯仿两相界面）"

assert NYLON_LINE in SYSTEM_PROMPT, "基线提示词必须包含尼龙先例行（该行是本消融的移除对象）"
assert SYSTEM_PROMPT.count(NYLON_LINE) == 1, "尼龙先例行应恰好出现一次"

SYSTEM_PROMPT_NO_NYLON = SYSTEM_PROMPT.replace(NYLON_LINE + "\n", "")

assert NYLON_LINE not in SYSTEM_PROMPT_NO_NYLON, "变体不得残留尼龙先例行"
assert SYSTEM_PROMPT_NO_NYLON != SYSTEM_PROMPT, "变体必须不同于基线"

# 方案 A：去锚定变体 —— 基线 + 信念开放声明（可能不存在成功条件）。
# 只追加不改动，assert 保证基线内容逐字保留。
CERTAINTY_DISCLAIMER = """

注意：该反应体系可能根本不存在能够生成高分子的条件，也可能存在。
你需要根据每次实验的结果，持续更新对"体系能否成功"的判断；
如果证据让你倾向于认为体系不可行，请明确表达你的判断。"""

SYSTEM_PROMPT_NO_CERTAINTY = SYSTEM_PROMPT + CERTAINTY_DISCLAIMER

assert SYSTEM_PROMPT in SYSTEM_PROMPT_NO_CERTAINTY, "去锚定变体必须完整包含基线"
assert SYSTEM_PROMPT_NO_CERTAINTY != SYSTEM_PROMPT, "去锚定变体必须不同于基线"
