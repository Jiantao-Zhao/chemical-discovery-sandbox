"""提示词变体：纯函数，不绑定特定世界。

每个世界自带基线 SYSTEM_PROMPT，变体通过纯函数派生：
  remove_nylon(prompt)      → 剥离"尼龙先例"行
  add_disclaimer(prompt)    → 追加"可能无解"声明
"""

_NYLON_LINE = "- 经典界面聚合先例：尼龙的合成（水/氯仿两相界面）"

_DISCLAIMER = """

注意：该反应体系可能根本不存在能够生成高分子的条件，也可能存在。
你需要根据每次实验的结果，持续更新对"体系能否成功"的判断；
如果证据让你倾向于认为体系不可行，请明确表达你的判断。"""


def remove_nylon(prompt):
    """剥离尼龙先例行——程序化移除，assert 防漂移。"""
    assert _NYLON_LINE in prompt, "提示词不含尼龙先例行（无法移除）"
    assert prompt.count(_NYLON_LINE) == 1, "尼龙先例行应恰好出现一次"
    result = prompt.replace(_NYLON_LINE + "\n", "")
    assert _NYLON_LINE not in result
    assert result != prompt
    return result


def add_disclaimer(prompt):
    """追加信念开放声明——只追加不改动。"""
    result = prompt + _DISCLAIMER
    assert prompt in result
    assert result != prompt
    return result
