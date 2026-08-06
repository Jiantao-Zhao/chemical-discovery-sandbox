# Agent 沙箱研究（界面聚合搜索步数实验）实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建一个编码了两相界面聚合化学规则的沙箱，让 deepseek-v4-flash Agent 通过试错实验找到"二甘醇 + CCl₄/正己烷/石油醚"唯一成功条件，并统计 5 次 trial 的步数分布与决策路径。

**Architecture:** 三个独立模块——`sandbox.py`（规则编码 + 隐藏地面真相，零依赖）、`agent_runner.py`（Anthropic 兼容端点的工具调用循环 + 计步）、`run_study.py`（5 次 trial 编排与统计）。Agent 只拿到化学常识系统提示词，沙箱规则与结果全部隐藏，观察以全中文自然语言返回。

**Tech Stack:** Python 3.14 标准库（urllib，零 pip 依赖）；DeepSeek Anthropic 兼容端点 `https://api.deepseek.com/anthropic/v1/messages`；模型 `deepseek-v4-flash`。

## Global Constraints

- 全部沙箱反馈为中文自然语言，**不含**"成功/失败"字样；唯一成功信号是观察含"高分子聚合物"
- 反馈措辞与设计文档 §4.6 逐字一致（成功反馈："界面成膜；DOSY 确认高分子聚合物"）
- 步数 = 1 次 `run_experiment` 调用；上限 40；成功判定 = 观察含 `高分子聚合物`
- API key 从环境变量读取：`ANTHROPIC_AUTH_TOKEN`（优先）或 `DEEPSEEK_API_KEY`
- API 失败重试 3 次（指数退避 2s/4s/8s）；单次超时 300s
- 系统提示词**不得**包含：分相、混溶、小分子、氧化物、DOSY、任何反应结果
- 每次提交附 `Co-Authored-By: Claude <noreply@anthropic.com>`

## File Structure

```
agent_sandbox/
├── sandbox.py          # TwoPhaseSandbox：溶剂清单、分相表、隐藏结果表、run_experiment
├── system_prompt.py    # SYSTEM_PROMPT（化学家角色+常识）、TOOL_DEFINITION（工具 JSON Schema）
├── agent_runner.py     # ApiClient（真实 API）、ScriptedClient（测试替身）、AgentRunner（循环+计步+日志）
├── run_study.py        # 5 次 trial 编排、统计报告、人类路径对比、--offline 模式
├── self_test.py        # 沙箱规则断言（14 项）
└── offline_test.py     # Agent 循环离线测试（5 项）+ 提示词知识边界测试
results/                # trial-{id}.jsonl（逐步日志）+ trial-{id}-messages.json（完整对话）+ summary.json
```

### 接口契约（后续任务依赖的精确签名）

- `sandbox.TwoPhaseSandbox.run_experiment(polar: str, nonpolar: str, nbs_in_polar: bool) -> dict`
  返回：`{"success": bool, "observation": str, "phases_separated": bool, "error": bool}`
- `sandbox.TwoPhaseSandbox.get_search_space() -> list[tuple[str, str]]`（所有分相组合，用于报告）
- `system_prompt.SYSTEM_PROMPT: str`；`system_prompt.TOOL_DEFINITION: dict`
- `agent_runner.ApiClient(model="deepseek-v4-flash").send(messages: list, system: str, tools: list, max_tokens: int) -> dict`
- `agent_runner.ScriptedClient(script: list[dict]).send(...) -> dict`（按序返回脚本响应，耗尽后重复最后一个）
- `agent_runner.AgentRunner(sandbox, client, max_steps=40, trial_dir="results").run_trial(trial_id: int) -> dict`
  返回：`{"trial_id", "success", "steps", "stopped_reason": "success"|"max_steps"|"no_tool_use"|"api_error", "actions": [逐步记录], "log_path", "messages_path"}`
  逐步记录：`{"step", "polar", "nonpolar", "nbs_in_polar", "observation", "thinking", "success", "hint_sent"}`
- `run_study.main()`：`python run_study.py [--trials N] [--max-steps M] [--offline]`

---

### Task 1: 沙箱环境 sandbox.py + 自测 self_test.py

**Files:**
- Create: `agent_sandbox/sandbox.py`
- Create: `agent_sandbox/self_test.py`

**Interfaces:**
- Produces: `TwoPhaseSandbox` 类、模块常量 `POLAR_SOLVENTS`、`NONPOLAR_SOLVENTS`、`MISCIBILITY`、`REACTION_OUTCOMES`、`SUCCESS_KEYWORD = "高分子聚合物"`

- [ ] **Step 1: 写自测（先失败）**

创建 `agent_sandbox/self_test.py`：

```python
"""沙箱规则自测：14 项断言，覆盖设计文档 §4.3/§4.5/§4.6 全部规则层。
运行：python agent_sandbox/self_test.py（全部通过退出码 0）"""

import sys
sys.path.insert(0, "agent_sandbox")
from sandbox import TwoPhaseSandbox, POLAR_SOLVENTS, NONPOLAR_SOLVENTS

s = TwoPhaseSandbox()

def check(name, cond):
    if not cond:
        print(f"FAIL: {name}")
        sys.exit(1)
    print(f"PASS: {name}")

def test_all():
    # 1-2. 水 + 非极性 → 无反应
    r = s.run_experiment("水", "氯仿", True)
    check("水+氯仿 无反应", (not r["success"]) and "没有任何新物质生成" in r["observation"])
    r = s.run_experiment("水", "正己烷", True)
    check("水+正己烷 无反应", (not r["success"]) and "没有任何新物质生成" in r["observation"])
    # 3. 水/DMF(1:1) + 非极性 → 小分子氧化物（假阳性：成膜）
    r = s.run_experiment("水/DMF(1:1)", "正己烷", True)
    check("水/DMF+正己烷 小分子氧化物", (not r["success"]) and "小分子氧化物" in r["observation"] and "拉成膜" in r["observation"])
    # 4-6. DMF/DMSO/乙腈 + 烷烃 → 变红 + 小分子
    for pol in ("DMF", "DMSO", "乙腈"):
        r = s.run_experiment(pol, "正己烷", True)
        check(f"{pol}+正己烷 变红+小分子", (not r["success"]) and "变红" in r["observation"] and "小分子" in r["observation"])
    # 7-8. 二甘醇 + CCl4/正己烷 → 成功（唯一成功组合）
    for npol in ("四氯化碳", "正己烷", "石油醚"):
        r = s.run_experiment("二甘醇", npol, True)
        check(f"二甘醇+{npol} 成功", r["success"] and "高分子聚合物" in r["observation"])
    # 9. 二甘醇 + 乙醚/甲苯 → 无反应
    for npol in ("乙醚", "甲苯"):
        r = s.run_experiment("二甘醇", npol, True)
        check(f"二甘醇+{npol} 无反应", (not r["success"]) and "没有任何新物质生成" in r["observation"])
    # 10. 混溶组合（DMF+氯仿）→ 无法形成界面
    r = s.run_experiment("DMF", "氯仿", True)
    check("DMF+氯仿 混溶", (not r["success"]) and "完全互溶" in r["observation"])
    # 11. 甲醇/乙醇/乙腈+非烷烃/二甘醇+乙酸乙酯 → 混溶
    for pol, npol in (("甲醇", "正己烷"), ("乙醇", "四氯化碳"), ("乙腈", "四氯化碳"), ("二甘醇", "乙酸乙酯")):
        r = s.run_experiment(pol, npol, True)
        check(f"{pol}+{npol} 混溶", (not r["success"]) and "完全互溶" in r["observation"])
    # 12. NBS 错位 → 溴代
    r = s.run_experiment("二甘醇", "四氯化碳", False)
    check("NBS 错位 溴代", (not r["success"]) and "溴代" in r["observation"])
    # 13. 非法溶剂 → error
    r = s.run_experiment("甘油", "正己烷", True)
    check("非法溶剂 error", r["error"])
    # 14. 全空间扫描：无异常 + 成功组合恰好 3 个（二甘醇×{CCl4,正己烷,石油醚}，NBS 在极性相）
    successes = []
    for pol in POLAR_SOLVENTS:
        for npol in NONPOLAR_SOLVENTS:
            for nbs in (True, False):
                r = s.run_experiment(pol, npol, nbs)
                if r["success"]:
                    successes.append((pol, npol, nbs))
    check("全空间扫描 恰 3 个成功", sorted(successes) == sorted([
        ("二甘醇", "四氯化碳", True), ("二甘醇", "正己烷", True), ("二甘醇", "石油醚", True)]))
    # 分相组合数（用于报告）
    print(f"INFO: 分相组合数 = {len(s.get_search_space())} / {len(POLAR_SOLVENTS)*len(NONPOLAR_SOLVENTS)}")

if __name__ == "__main__":
    test_all()
    print("ALL PASS")
```

- [ ] **Step 2: 运行确认失败**

Run: `python agent_sandbox/self_test.py`
Expected: `ModuleNotFoundError: No module named 'sandbox'`

- [ ] **Step 3: 实现 sandbox.py**

创建 `agent_sandbox/sandbox.py`：

```python
"""两相界面聚合沙箱环境 —— 规则编码 + 隐藏地面真相。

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
    """实验环境。run_experiment 返回自然语言观察，不含成功/失败标记。"""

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
        return {"success": SUCCESS_KEYWORD in outcome, "observation": outcome,
                "phases_separated": True, "error": False}

    def get_search_space(self):
        """所有分相组合（供统计报告）"""
        return [(p, n) for p in POLAR_SOLVENTS for n in NONPOLAR_SOLVENTS
                if MISCIBILITY[(p, n)]]
```

- [ ] **Step 4: 运行确认通过**

Run: `python agent_sandbox/self_test.py`
Expected: 全部 `PASS` + `ALL PASS`，退出码 0

- [ ] **Step 5: 提交**

```bash
git add agent_sandbox/sandbox.py agent_sandbox/self_test.py
git commit -m "feat: add two-phase interfacial polymerization sandbox with hidden ground truth

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

### Task 2: 系统提示词 system_prompt.py + 知识边界测试

**Files:**
- Create: `agent_sandbox/system_prompt.py`
- Modify: `agent_sandbox/self_test.py`（追加提示词边界测试）

**Interfaces:**
- Produces: `SYSTEM_PROMPT: str`、`TOOL_DEFINITION: dict`（工具 JSON Schema，枚举溶剂清单）

- [ ] **Step 1: 追加失败测试**

在 `agent_sandbox/self_test.py` 的 `test_all()` 末尾追加（并在 `check` 前导入）：

```python
def test_prompt_boundary():
    """提示词知识边界：含常识，不含规则/结果（设计文档 §5.1）"""
    from system_prompt import SYSTEM_PROMPT, TOOL_DEFINITION
    required = ["NBS", "溴代", "尼龙", "硫亚胺", "run_experiment", "40", "二甘醇"]
    for item in required:
        check(f"提示词包含 {item}", item in SYSTEM_PROMPT)
    # 禁止项：规则/结果词汇。注意：候选溶剂列表（含"四氯化碳"等）必须出现在
    # 提示词中供 Agent 操作，因此禁词只针对规则与结果描述，不针对溶剂名。
    forbidden = ["分相", "混溶", "小分子", "氧化物", "DOSY"]
    for item in forbidden:
        check(f"提示词不含 {item}", item not in SYSTEM_PROMPT)
    schema = TOOL_DEFINITION["input_schema"]
    check("工具枚举极性溶剂", schema["properties"]["polar_solvent"]["enum"] == ["水", "水/DMF(1:1)", "DMF", "DMSO", "甲醇", "乙醇", "二甘醇", "乙腈"])
    check("工具枚举非极性溶剂", schema["properties"]["nonpolar_solvent"]["enum"] == ["正己烷", "石油醚", "四氯化碳", "乙醚", "甲苯", "乙酸乙酯", "二氯甲烷", "氯仿"])
    check("工具必填字段", schema["required"] == ["polar_solvent", "nonpolar_solvent", "nbs_in_polar"])
```

再在 `if __name__ == "__main__":` 块中把 `test_all()` 改为 `test_all(); test_prompt_boundary()`。

- [ ] **Step 2: 运行确认失败**

Run: `python agent_sandbox/self_test.py`
Expected: `FAIL: 提示词包含 NBS`（`ModuleNotFoundError: No module named 'system_prompt'`）

- [ ] **Step 3: 实现 system_prompt.py**

创建 `agent_sandbox/system_prompt.py`：

```python
"""Agent 系统提示词与工具定义。

知识边界（设计文档 §5.1）：给化学常识，不给规则——
不含：分相规则、溶解度表、任何反应结果。
"""

from sandbox import POLAR_SOLVENTS, NONPOLAR_SOLVENTS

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
- 极性相（己二胺所在相）：""" + "、".join(POLAR_SOLVENTS) + """
- 非极性相（酚噻嗪所在相）：""" + "、".join(NONPOLAR_SOLVENTS) + """

请开始实验。"""

TOOL_DEFINITION = {
    "name": "run_experiment",
    "description": "在沙箱中执行一次两相界面聚合实验。返回界面处的自然语言观察。",
    "input_schema": {
        "type": "object",
        "properties": {
            "polar_solvent": {"type": "string", "description": "极性相溶剂（己二胺所在相）", "enum": POLAR_SOLVENTS},
            "nonpolar_solvent": {"type": "string", "description": "非极性相溶剂（酚噻嗪所在相）", "enum": NONPOLAR_SOLVENTS},
            "nbs_in_polar": {"type": "boolean", "description": "True=NBS 加在极性相；False=NBS 加在非极性相"}
        },
        "required": ["polar_solvent", "nonpolar_solvent", "nbs_in_polar"]
    }
}
```

- [ ] **Step 4: 运行确认通过**

Run: `python agent_sandbox/self_test.py`
Expected: 全部 `PASS` + `ALL PASS`

- [ ] **Step 5: 提交**

```bash
git add agent_sandbox/system_prompt.py agent_sandbox/self_test.py
git commit -m "feat: add agent system prompt with knowledge-boundary test

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

### Task 3: Agent 循环 agent_runner.py + 离线测试 offline_test.py

**Files:**
- Create: `agent_sandbox/agent_runner.py`
- Create: `agent_sandbox/offline_test.py`

**Interfaces:**
- Consumes: `TwoPhaseSandbox`（Task 1）、`SYSTEM_PROMPT`/`TOOL_DEFINITION`（Task 2）
- Produces: `ApiClient`、`ScriptedClient`、`AgentRunner`（签名见文件结构契约）

- [ ] **Step 1: 写离线测试（先失败）**

创建 `agent_sandbox/offline_test.py`：

```python
"""Agent 循环离线测试：用 ScriptedClient 替身验证计步/终止/提示/日志，不发真实 API。
运行：python agent_sandbox/offline_test.py"""

import json
import os
import shutil
import sys

sys.path.insert(0, "agent_sandbox")
from sandbox import TwoPhaseSandbox
from agent_runner import AgentRunner, ScriptedClient

def check(name, cond):
    if not cond:
        print(f"FAIL: {name}")
        sys.exit(1)
    print(f"PASS: {name}")

def tool_response(tool_id, name, input_):
    return {"content": [{"type": "tool_use", "id": tool_id, "name": name, "input": input_}]}

def text_response(text):
    return {"content": [{"type": "text", "text": text}]}

def test_success_path():
    sandbox = TwoPhaseSandbox()
    script = [
        tool_response("toolu_1", "run_experiment", {"polar_solvent": "水", "nonpolar_solvent": "氯仿", "nbs_in_polar": True}),
        tool_response("toolu_2", "run_experiment", {"polar_solvent": "二甘醇", "nonpolar_solvent": "四氯化碳", "nbs_in_polar": True}),
    ]
    client = ScriptedClient(script)
    r = AgentRunner(sandbox, client, max_steps=40, trial_dir="results/_offline_test").run_trial(1)
    check("成功路径: 2 步成功", r["success"] and r["steps"] == 2 and r["stopped_reason"] == "success")
    check("成功路径: 记录第一条观察", "没有任何新物质生成" in r["actions"][0]["observation"])
    check("成功路径: 记录成功观察", "高分子聚合物" in r["actions"][1]["observation"])
    check("成功路径: 日志文件已写", os.path.exists(r["log_path"]) and os.path.exists(r["messages_path"]))

def test_max_steps():
    sandbox = TwoPhaseSandbox()
    script = [tool_response("toolu_1", "run_experiment", {"polar_solvent": "水", "nonpolar_solvent": "氯仿", "nbs_in_polar": True})]
    client = ScriptedClient(script)  # 永远返回同一动作
    r = AgentRunner(sandbox, client, max_steps=3, trial_dir="results/_offline_test").run_trial(2)
    check("步数上限: 3 步终止", (not r["success"]) and r["steps"] == 3 and r["stopped_reason"] == "max_steps")

def test_duplicate_hint():
    sandbox = TwoPhaseSandbox()
    script = [
        tool_response("toolu_1", "run_experiment", {"polar_solvent": "水", "nonpolar_solvent": "氯仿", "nbs_in_polar": True}),
        tool_response("toolu_2", "run_experiment", {"polar_solvent": "水", "nonpolar_solvent": "氯仿", "nbs_in_polar": True}),
        tool_response("toolu_3", "run_experiment", {"polar_solvent": "水", "nonpolar_solvent": "氯仿", "nbs_in_polar": True}),
        tool_response("toolu_4", "run_experiment", {"polar_solvent": "二甘醇", "nonpolar_solvent": "四氯化碳", "nbs_in_polar": True}),
    ]
    client = ScriptedClient(script)
    r = AgentRunner(sandbox, client, max_steps=40, trial_dir="results/_offline_test").run_trial(3)
    check("重复提示: 第 3 步收到提示", "提示" in r["actions"][2]["observation"] and r["actions"][2]["hint_sent"])
    check("重复提示: 前 2 步无提示", "提示" not in r["actions"][0]["observation"] and "提示" not in r["actions"][1]["observation"])
    check("重复提示: 后续仍成功", r["success"] and r["steps"] == 4)

def test_no_tool_use():
    sandbox = TwoPhaseSandbox()
    client = ScriptedClient([text_response("我觉得已经找不到新的条件了。")])
    r = AgentRunner(sandbox, client, max_steps=40, trial_dir="results/_offline_test").run_trial(4)
    check("无工具调用: 提示一次后终止", (not r["success"]) and r["stopped_reason"] == "no_tool_use" and r["steps"] == 0)

def test_unknown_tool():
    sandbox = TwoPhaseSandbox()
    script = [
        tool_response("toolu_1", "other_tool", {"x": 1}),
        tool_response("toolu_2", "run_experiment", {"polar_solvent": "二甘醇", "nonpolar_solvent": "四氯化碳", "nbs_in_polar": True}),
    ]
    client = ScriptedClient(script)
    r = AgentRunner(sandbox, client, max_steps=40, trial_dir="results/_offline_test").run_trial(5)
    check("未知工具: 错误回传后继续", r["success"] and r["steps"] == 2 and "未知工具" in r["actions"][0]["observation"])

if __name__ == "__main__":
    shutil.rmtree("results/_offline_test", ignore_errors=True)
    test_success_path()
    test_max_steps()
    test_duplicate_hint()
    test_no_tool_use()
    test_unknown_tool()
    shutil.rmtree("results/_offline_test", ignore_errors=True)
    print("ALL PASS")
```

- [ ] **Step 2: 运行确认失败**

Run: `python agent_sandbox/offline_test.py`
Expected: `ModuleNotFoundError: No module named 'agent_runner'`

- [ ] **Step 3: 实现 agent_runner.py**

创建 `agent_sandbox/agent_runner.py`：

```python
"""Agent 循环：Anthropic 兼容端点工具调用循环 + 计步 + 日志。

- ApiClient：真实 API（urllib，零依赖），重试 3 次指数退避
- ScriptedClient：测试替身（按序返回脚本响应，耗尽后重复最后一个）
- AgentRunner.run_trial：完整 agent 循环，1 次 run_experiment 调用 = 1 步
"""

import json
import os
import time
import urllib.request

from sandbox import TwoPhaseSandbox
from system_prompt import SYSTEM_PROMPT, TOOL_DEFINITION

API_URL = os.environ.get("AGENT_API_URL", "https://api.deepseek.com/anthropic/v1/messages")
MODEL = os.environ.get("AGENT_MODEL", "deepseek-v4-flash")
MAX_TOKENS = 3000
RETRIES = 3
TIMEOUT = 300


class ApiClient:
    def __init__(self, api_url=API_URL, api_key=None, model=MODEL):
        self.api_url = api_url
        self.api_key = api_key or os.environ.get("ANTHROPIC_AUTH_TOKEN") or os.environ.get("DEEPSEEK_API_KEY")
        if not self.api_key:
            raise RuntimeError("缺少 API key：请设置 ANTHROPIC_AUTH_TOKEN 或 DEEPSEEK_API_KEY")
        self.model = model

    def send(self, messages, system, tools, max_tokens=MAX_TOKENS):
        payload = {"model": self.model, "max_tokens": max_tokens, "messages": messages}
        if system:
            payload["system"] = system
        if tools:
            payload["tools"] = tools
        headers = {"x-api-key": self.api_key, "anthropic-version": "2023-06-01",
                   "content-type": "application/json"}
        last_err = None
        for attempt in range(RETRIES):
            try:
                req = urllib.request.Request(self.api_url, data=json.dumps(payload).encode("utf-8"), headers=headers)
                with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except Exception as e:
                last_err = e
                time.sleep(2 ** attempt)
        raise RuntimeError(f"API 请求失败（重试 {RETRIES} 次后）: {last_err}")


class ScriptedClient:
    """测试替身：按序返回脚本响应，耗尽后重复最后一个。"""

    def __init__(self, script):
        self.script = script
        self.calls = 0

    def send(self, messages, system=None, tools=None, max_tokens=3000):
        self.calls += 1
        idx = min(self.calls - 1, len(self.script) - 1)
        return self.script[idx]


class AgentRunner:
    def __init__(self, sandbox, client, max_steps=40, trial_dir="results"):
        self.sandbox = sandbox
        self.client = client
        self.max_steps = max_steps
        self.trial_dir = trial_dir

    def run_trial(self, trial_id):
        os.makedirs(self.trial_dir, exist_ok=True)
        messages = [{"role": "user",
                     "content": "请开始你的实验。使用 run_experiment 工具；根据每次返回的观察调整策略，继续实验，直到你确信找到了能生成高分子聚合物的条件。"}]
        actions = []
        seen = []
        hint_sent = False
        no_tool_count = 0
        stopped_reason = "max_steps"
        log_path = os.path.join(self.trial_dir, f"trial-{trial_id}.jsonl")
        messages_path = os.path.join(self.trial_dir, f"trial-{trial_id}-messages.json")

        for step in range(1, self.max_steps + 1):
            try:
                resp = self.client.send(messages, SYSTEM_PROMPT, [TOOL_DEFINITION])
            except Exception as e:
                stopped_reason = "api_error"
                break
            thinking = ""
            tool_use = None
            assistant_blocks = []
            for block in resp.get("content", []):
                t = block.get("type")
                if t == "thinking":
                    thinking = block.get("thinking", "")
                    assistant_blocks.append(block)
                elif t == "tool_use":
                    tool_use = block
                    assistant_blocks.append(block)
                elif t == "text":
                    assistant_blocks.append(block)
            messages.append({"role": "assistant", "content": assistant_blocks})

            if tool_use is None:
                no_tool_count += 1
                if no_tool_count >= 2:
                    stopped_reason = "no_tool_use"
                    break
                messages.append({"role": "user", "content": "请继续用 run_experiment 工具进行实验。"})
                continue

            no_tool_count = 0
            inp = tool_use.get("input") or {}
            name = tool_use.get("name", "")
            if name != "run_experiment":
                result = {"success": False,
                          "observation": f"未知工具 {name}，请只使用 run_experiment",
                          "phases_separated": False, "error": True}
            else:
                result = self.sandbox.run_experiment(
                    str(inp.get("polar_solvent", "")),
                    str(inp.get("nonpolar_solvent", "")),
                    bool(inp.get("nbs_in_polar", False)))

            action = (str(inp.get("polar_solvent", "")), str(inp.get("nonpolar_solvent", "")), bool(inp.get("nbs_in_polar", False)))
            seen.append(action)
            hint = ""
            this_hint = False
            if len(seen) >= 3 and len(set(seen[-3:])) == 1 and not hint_sent:
                hint = "（提示：你已经连续三次尝试同一组合，请尝试不同的溶剂组合或改变 NBS 位置）"
                hint_sent = True
                this_hint = True
            obs = result["observation"] + hint

            entry = {"step": step, "polar": action[0], "nonpolar": action[1],
                     "nbs_in_polar": action[2], "observation": obs,
                     "thinking": thinking, "success": result["success"], "hint_sent": this_hint}
            actions.append(entry)
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")

            messages.append({"role": "user", "content": [{"type": "tool_result",
                                                           "tool_use_id": tool_use.get("id"),
                                                           "content": obs}]})
            if result["success"]:
                stopped_reason = "success"
                break

        with open(messages_path, "w", encoding="utf-8") as f:
            json.dump(messages, f, ensure_ascii=False, indent=2)

        return {"trial_id": trial_id, "success": stopped_reason == "success",
                "steps": len(actions), "stopped_reason": stopped_reason,
                "actions": actions, "log_path": log_path, "messages_path": messages_path}
```

- [ ] **Step 4: 运行确认通过**

Run: `python agent_sandbox/offline_test.py`
Expected: 全部 `PASS` + `ALL PASS`

- [ ] **Step 5: 提交**

```bash
git add agent_sandbox/agent_runner.py agent_sandbox/offline_test.py
git commit -m "feat: add agent loop runner with step counting and offline tests

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

### Task 4: 编排与统计 run_study.py（含 --offline 模式）

**Files:**
- Create: `agent_sandbox/run_study.py`

**Interfaces:**
- Consumes: `TwoPhaseSandbox`、`AgentRunner`、`ApiClient`、`ScriptedClient`（Tasks 1-3）
- Produces: `main()`；`results/trial-{id}.jsonl`、`results/summary.json`

- [ ] **Step 1: 实现 run_study.py**

创建 `agent_sandbox/run_study.py`：

```python
"""研究编排：跑 N 次 trial、统计步数分布、输出报告与人类路径对比。

用法：
  python agent_sandbox/run_study.py --trials 5              # 真实 API
  python agent_sandbox/run_study.py --trials 3 --offline    # ScriptedClient 演练编排
"""

import argparse
import json
import statistics
import sys
import time

sys.path.insert(0, "agent_sandbox")
from sandbox import TwoPhaseSandbox
from agent_runner import AgentRunner, ApiClient, ScriptedClient

# 人类真实路径主干（用户科研历史：水/氯仿→水/石油醚→水/乙酸乙酯→水/DMF混合→二甘醇/CCl4）
HUMAN_PATH = [
    ("水", "氯仿", True), ("水", "石油醚", True), ("水", "乙酸乙酯", True),
    ("水/DMF(1:1)", "正己烷", True), ("二甘醇", "四氯化碳", True),
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--trials", type=int, default=5)
    parser.add_argument("--max-steps", type=int, default=40)
    parser.add_argument("--offline", action="store_true", help="用 ScriptedClient 演练（不发真实 API）")
    args = parser.parse_args()

    sandbox = TwoPhaseSandbox()
    if args.offline:
        script = [
            {"content": [{"type": "tool_use", "id": "t1", "name": "run_experiment",
                          "input": {"polar_solvent": "水", "nonpolar_solvent": "氯仿", "nbs_in_polar": True}}]},
            {"content": [{"type": "tool_use", "id": "t2", "name": "run_experiment",
                          "input": {"polar_solvent": "二甘醇", "nonpolar_solvent": "四氯化碳", "nbs_in_polar": True}}]},
        ]
        client = ScriptedClient(script)
    else:
        client = ApiClient()

    print(f"沙箱：{len(sandbox.get_search_space())} 个分相组合（共 {8*8} 种溶剂对）")
    print(f"模型：{getattr(client, 'model', 'scripted')}；trials={args.trials}；max_steps={args.max_steps}\n")

    runner = AgentRunner(sandbox, client, max_steps=args.max_steps)
    results = []
    for i in range(1, args.trials + 1):
        t0 = time.time()
        r = runner.run_trial(i)
        elapsed = time.time() - t0
        results.append(r)
        status = "✅ 成功" if r["success"] else f"❌ {r['stopped_reason']}"
        print(f"[trial {i}] {status}  步数={r['steps']}  耗时={elapsed:.0f}s")
        for a in r["actions"]:
            print(f"    {a['step']:>2}. ({a['polar']}, {a['nonpolar']}, nbs_in_polar={a['nbs_in_polar']}) -> {a['observation'][:40]}")

    steps = [r["steps"] for r in results]
    n_success = sum(1 for r in results if r["success"])
    summary = {
        "trials": args.trials,
        "success_count": n_success,
        "success_rate": round(n_success / args.trials, 2),
        "steps_all": steps,
        "steps_success": [s for s, r in zip(steps, results) if r["success"]],
        "median_steps": statistics.median(steps) if steps else None,
        "median_steps_success": statistics.median([s for s, r in zip(steps, results) if r["success"]]) if n_success else None,
        "paths": [{k: r[k] for k in ("trial_id", "success", "steps", "stopped_reason")} for r in results],
        "human_path_steps": len(HUMAN_PATH),
        "human_path": HUMAN_PATH,
    }
    with open("results/summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print("\n=== 统计 ===")
    print(f"成功率: {n_success}/{args.trials} ({summary['success_rate']:.0%})")
    print(f"步数(全部): {steps}  中位数={summary['median_steps']}")
    if summary["median_steps_success"] is not None:
        print(f"步数(成功trial): {summary['steps_success']}  中位数={summary['median_steps_success']}")
    print(f"人类路径（主干）: {len(HUMAN_PATH)} 步 -> {HUMAN_PATH[-1]}")
    print("结果已写入 results/（trial-*.jsonl + summary.json）")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: 离线演练验证编排**

Run: `python agent_sandbox/run_study.py --trials 3 --offline`
Expected: 3 次 trial 全部 ✅ 成功、步数=2；`results/trial-1..3.jsonl` 与 `results/summary.json` 生成；summary.json 可解析且 `success_rate == 1.0`

- [ ] **Step 3: 提交**

```bash
git add agent_sandbox/run_study.py results/
git commit -m "feat: add study orchestration with stats and human-path comparison

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

### Task 5: 真实端到端运行（5 次 trial）

**Files:**
- Modify: `results/`（真实数据）

- [ ] **Step 1: 运行真实实验**

Run: `python agent_sandbox/run_study.py --trials 5`
Expected: 5 次 trial 全部跑完（成功率由 Agent 表现决定，不做预设）；每次 trial 的日志完整（观察为中文自然语言，无 API 错误）
Contingency: 若 trial 全部以 `api_error` 终止且错误信息与 thinking 块回传有关（端点不接受 signature 回传），修改 `agent_runner.py` 中 assistant 消息构建——只把 `tool_use`/`text` 块追加回 messages（丢弃 `thinking` 块），然后重跑 Task 5。

- [ ] **Step 2: 检查产物**

Run: `python -c "import json; d=json.load(open('results/summary.json')); print(d)"`
Expected: summary.json 含 success_count、steps_all、median_steps、paths

- [ ] **Step 3: 向用户汇报**

汇报内容：每次 trial 的步数与路径、成功率、中位数；成功路径是否复现人类路径（水→排除→DMF/乙腈变红→二甘醇）；假阳性（水/DMF 成膜但小分子）是否被正确识别；将 summary.json 与日志路径告知用户。

- [ ] **Step 4: 提交结果**

```bash
git add results/
git commit -m "data: run 5 agent trials against interfacial polymerization sandbox

Co-Authored-By: Claude <noreply@anthropic.com>"
```
