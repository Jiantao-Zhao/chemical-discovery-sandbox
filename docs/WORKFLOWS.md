# 可复用 Workflows

> 架构：**执行层（runner.py）通用 + 世界（worlds/*.py）单文件内聚**。
> 新增世界 = 写一个 `.py` 文件 + 注册一行，不碰任何骨架代码。

## 世界一览

| 世界 | 文件 | 对应论文 |
|---|---|---|
| interfacial-polymerization | `worlds/interfacial.py` | Fig.6 — CCl₄-二甘醇界面聚合 |
| open-solvents | `worlds/open_solvents.py` | 方法论实验 — 自发提议溶剂 |

每世界 = 一个文件，含规则（Agent 不可见）+ 提示词（知识边界）+ 工具定义 + 人类路径（可选）。

## 环境准备

```bash
export ANTHROPIC_AUTH_TOKEN="sk-..."     # 或 DEEPSEEK_API_KEY
export AGENT_API_URL="https://api.deepseek.com/anthropic/v1/messages"  # 可选
export AGENT_MODEL="deepseek-v4-flash"   # 可选
```

离线验证（不发 API）：在任何命令加 `--offline`。

## W1：跑一项研究

```bash
# 基线（interfacial，封闭溶剂空间）
python agent_sandbox/run_study.py --world interfacial --trials 5

# 消融：去尼龙先例
python agent_sandbox/run_study.py --world interfacial --prompt no-nylon --trials 5

# 方案 A：信念去锚定（solvable / unsolvable）
python agent_sandbox/run_study.py --world interfacial --prompt no-certainty --world-type solvable --trials 5
python agent_sandbox/run_study.py --world interfacial --prompt no-certainty --world-type unsolvable --trials 5

# 方案 B：开放溶剂空间
python agent_sandbox/run_study.py --world open-solvents --trials 5

# 自定义输出目录（不覆盖已提交数据）
python agent_sandbox/run_study.py --world interfacial --trials 1 --out-dir results/_sanity
```

输出：`{out-dir}/summary.json` + `trial-*.jsonl`（每步 thinking 痕迹）+ `trial-*-messages.json`。

历史组合输出目录（已有数据不覆盖）：
- `interfacial + baseline` → `results/`
- `interfacial + no-nylon` → `results/ablation-no-nylon/`
- `interfacial + no-certainty` → `results/world-{solvable,unsolvable}/`
- `open-solvents` → `results/open-solvents/`

## W2：离线验证（不发 API）

```bash
# 世界规则 + 提示词知识边界 + 开放空间
python agent_sandbox/self_test.py

# runner 循环机制（计步/终止/提示/stall guard/多工具）
python agent_sandbox/offline_test.py

# 端到端编排演练
python agent_sandbox/run_study.py --world interfacial --trials 1 --offline --out-dir results/_sanity
python agent_sandbox/run_study.py --world open-solvents --trials 1 --offline --out-dir results/_sanity
```

## W3：数据检查

### summary.json schema

```json
{
  "world": "interfacial-polymerization",
  "prompt": "baseline",
  "world_type": "solvable",
  "trials": 5,
  "success_count": 4,
  "success_rate": 0.8,
  "steps_all": [15, 20, 16, 14, 14],
  "steps_success": [15, 20, 16, 14],
  "median_steps": 15,
  "median_steps_success": 15,
  "paths": [{"trial_id": 1, "success": true, "steps": 15, "stopped_reason": "success"}, ...],
  "human_path": [["水","氯仿",true], ...],
  "human_path_steps": 5,
  "config": {
    "model": "deepseek-v4-flash",
    "api_url": "https://api.deepseek.com/anthropic/v1/messages",
    "command": "python agent_sandbox/run_study.py --world interfacial",
    "timestamp": "2026-08-08T14:30:00"
  },
  "diglyme_first_register": [...]   // open-solvents 专属
}
```

### thinking JSONL 契约（每行一条记录）

```json
{"step": 1, "tool": "run_experiment", "polar_solvent": "水", "nonpolar_solvent": "氯仿", "nbs_in_polar": true, "observation": "界面处没有任何新物质生成", "thinking": "...", "success": false, "hint_sent": false, "error": false}
```

**thinking 字段必须保留**——所有工具调用的思考过程都在这里，不可省略。

## W4：新增世界（四要素模板）

```python
# worlds/my_story.py
"""世界：<论文章节> —— <一句话描述>"""

# 1. 规则层（Agent 不可见）
class MySandbox:
    name = "my-story"
    description = "..."

    def __init__(self, ...):
        ...

    @property
    def system_prompt(self):
        return SYSTEM_PROMPT

    @property
    def tools(self):
        return [TOOL_DEF]

    @property
    def human_path(self):
        return HUMAN_PATH  # 或 None

    def dispatch(self, tool_name, args):
        """runner 唯一入口。返回 {observation, success, error[, step=False]}。
        step=False: 不计入实验步数（如 register 类准备工具）。"""
        ...

# 2. 知识层（Agent 可见：提示词 + 工具 schema）
SYSTEM_PROMPT = """..."""
TOOL_DEF = {"name": "...", "input_schema": {...}}

# 3. 人类路径（对比基准，可选）
HUMAN_PATH = [(...), ...]
```

然后在 `run_study.py` 的 WORLDS 注册表中加一行：
```python
"my-story": {
    "make": lambda: MySandbox(),
    "name": "my-story",
    "description": "...",
    "human_path": HUMAN_PATH,
},
```

加对应的输出目录映射（可选，否则自动 fallback 到 `results/_custom/`）。

## 命令速查

| 操作 | 命令 |
|---|---|
| 跑基线 | `python agent_sandbox/run_study.py --world interfacial --trials 5` |
| 跑消融 | `python agent_sandbox/run_study.py --world interfacial --prompt no-nylon --trials 5` |
| 跑方案 A | `python agent_sandbox/run_study.py --world interfacial --prompt no-certainty --world-type unsolvable` |
| 跑方案 B | `python agent_sandbox/run_study.py --world open-solvents --trials 5` |
| 离线演练 | 加 `--offline --out-dir results/_sanity` |
| 规则自测 | `python agent_sandbox/self_test.py` |
| 循环测试 | `python agent_sandbox/offline_test.py` |
| 全部测试 | `python agent_sandbox/self_test.py && python agent_sandbox/offline_test.py` |
