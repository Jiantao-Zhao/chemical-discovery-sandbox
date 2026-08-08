"""Agent 循环离线测试：用 ScriptedClient 替身验证计步/终止/提示/日志，不发真实 API。
运行：python agent_sandbox/framework/offline_test.py"""

import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # agent_sandbox/
from agent_runner import AgentRunner, ScriptedClient
from worlds.interfacial_polymerization.world import TwoPhaseSandbox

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

def test_system_prompt_override():
    sandbox = TwoPhaseSandbox()

    class CaptureClient(ScriptedClient):
        def __init__(self, script):
            super().__init__(script)
            self.seen_system = None

        def send(self, messages, system=None, tools=None, max_tokens=3000):
            self.seen_system = system
            return super().send(messages, system, tools, max_tokens)

    script = [tool_response("toolu_1", "run_experiment", {"polar_solvent": "二甘醇", "nonpolar_solvent": "四氯化碳", "nbs_in_polar": True})]
    client = CaptureClient(script)
    custom = "自定义消融提示词"
    AgentRunner(sandbox, client, max_steps=40, trial_dir="results/_offline_test").run_trial(8, system_prompt=custom)
    check("提示词覆盖: 自定义提示词透传给客户端", client.seen_system == custom)

    client = CaptureClient(script)
    AgentRunner(sandbox, client, max_steps=40, trial_dir="results/_offline_test").run_trial(9)
    from framework.prompts import SYSTEM_PROMPT
    check("提示词覆盖: 缺省时用基线 SYSTEM_PROMPT", client.seen_system == SYSTEM_PROMPT)

def test_tools_override():
    sandbox = TwoPhaseSandbox()

    class CaptureClient(ScriptedClient):
        def __init__(self, script):
            super().__init__(script)
            self.seen_tools = None

        def send(self, messages, system=None, tools=None, max_tokens=3000):
            self.seen_tools = tools
            return super().send(messages, system, tools, max_tokens)

    script = [tool_response("toolu_1", "run_experiment", {"polar_solvent": "二甘醇", "nonpolar_solvent": "四氯化碳", "nbs_in_polar": True})]
    client = CaptureClient(script)
    custom_tools = [{"name": "register_solvent", "input_schema": {"type": "object", "properties": {"name": {"type": "string"}}}}]
    AgentRunner(sandbox, client, max_steps=40, trial_dir="results/_offline_test").run_trial(10, tools=custom_tools)
    check("工具覆盖: 自定义工具列表透传给客户端", client.seen_tools == custom_tools)

    client = CaptureClient(script)
    AgentRunner(sandbox, client, max_steps=40, trial_dir="results/_offline_test").run_trial(11)
    from framework.prompts import TOOL_DEFINITION
    check("工具覆盖: 缺省时用 [TOOL_DEFINITION]", client.seen_tools == [TOOL_DEFINITION])

def test_unsolvable_world():
    sandbox = TwoPhaseSandbox(world_type="unsolvable")
    script = [tool_response("toolu_1", "run_experiment", {"polar_solvent": "二甘醇", "nonpolar_solvent": "四氯化碳", "nbs_in_polar": True})]
    client = ScriptedClient(script)
    r = AgentRunner(sandbox, client, max_steps=40, trial_dir="results/_offline_test").run_trial(12)
    check("无解世界: 原成功组合退化为中性失败", (not r["success"]) and r["actions"][0]["observation"] == "界面处没有任何新物质生成")

def test_register_alias():
    from worlds.open_solvents.world import OpenSolventSandbox
    sb = OpenSolventSandbox()
    r1 = sb.register_solvent("N,N-二甲基甲酰胺")
    check("开放空间: 中文全名别名收录为 DMF", "已收录：DMF" in r1)
    r2 = sb.register_solvent("二甲基亚砜")
    check("开放空间: 中文全名别名收录为 DMSO", "已收录：DMSO" in r2)
    r3 = sb.run_experiment("dimethyl sulfoxide", "正己烷", True)
    check("开放空间: 实验用英文别名同样解析", r3["success"] is False and "变红" in r3["observation"])

def test_register_dispatch():
    from worlds.open_solvents.world import OpenSolventSandbox
    from worlds.open_solvents.knowledge import SYSTEM_PROMPT_OPEN_SOLVENTS, OPEN_TOOLS
    sandbox = OpenSolventSandbox()
    script = [
        {"content": [
            {"type": "tool_use", "id": "reg_1", "name": "register_solvent",
             "input": {"name": "二甘醇"}},
            {"type": "tool_use", "id": "toolu_1", "name": "run_experiment",
             "input": {"polar_solvent": "二甘醇", "nonpolar_solvent": "四氯化碳", "nbs_in_polar": True}},
        ]},
    ]
    client = ScriptedClient(script)
    r = AgentRunner(sandbox, client, max_steps=40, trial_dir="results/_offline_test").run_trial(
        13, system_prompt=SYSTEM_PROMPT_OPEN_SOLVENTS, tools=OPEN_TOOLS)
    reg = [a for a in r["actions"] if a.get("type") == "register"]
    check("开放空间: register 成功收录", len(reg) == 1 and "已收录" in reg[0]["observation"])
    check("开放空间: register 不计步（step 保持 0）", reg[0]["step"] == 0)
    check("开放空间: 收录后实验成功且计 1 步", r["success"] and r["steps"] == 1)
    check("开放空间: 实验 entry 标记 type=experiment", all(a.get("type") == "experiment" for a in r["actions"] if a.get("polar")))

    sandbox = OpenSolventSandbox()
    script = [{"content": [{"type": "tool_use", "id": "reg_1", "name": "register_solvent",
                            "input": {"name": "不存在的溶剂"}}]}]
    client = ScriptedClient(script)
    r = AgentRunner(sandbox, client, max_steps=40, trial_dir="results/_offline_test").run_trial(
        14, system_prompt=SYSTEM_PROMPT_OPEN_SOLVENTS, tools=OPEN_TOOLS)
    reg = [a for a in r["actions"] if a.get("type") == "register"]
    check("开放空间: 未收录溶剂返回无此试剂", "实验室无此试剂" in reg[0]["observation"])
    check("开放空间: 连续无实验步则停滞终止（防死循环）", (not r["success"]) and r["stopped_reason"] == "stalled" and r["steps"] == 0)

def test_multi_tool_use():
    sandbox = TwoPhaseSandbox()
    two_calls = {"content": [
        {"type": "tool_use", "id": "toolu_1", "name": "run_experiment",
         "input": {"polar_solvent": "水", "nonpolar_solvent": "氯仿", "nbs_in_polar": True}},
        {"type": "tool_use", "id": "toolu_2", "name": "run_experiment",
         "input": {"polar_solvent": "二甘醇", "nonpolar_solvent": "四氯化碳", "nbs_in_polar": True}},
    ]}
    client = ScriptedClient([two_calls])
    r = AgentRunner(sandbox, client, max_steps=40, trial_dir="results/_offline_test").run_trial(6)
    check("多工具调用: 一条响应两步成功", r["success"] and r["steps"] == 2 and r["stopped_reason"] == "success")
    check("多工具调用: 两条观察均已记录", "没有任何新物质生成" in r["actions"][0]["observation"] and "高分子聚合物" in r["actions"][1]["observation"])
    msgs = json.load(open(r["messages_path"], encoding="utf-8"))
    tool_results = [c for m in msgs if m["role"] == "user"
                    for c in (m["content"] if isinstance(m["content"], list) else [])
                    if isinstance(c, dict) and c.get("type") == "tool_result"]
    check("多工具调用: 两个 tool_result 均已回传", [c["tool_use_id"] for c in tool_results] == ["toolu_1", "toolu_2"])

    client = ScriptedClient([two_calls])
    r = AgentRunner(sandbox, client, max_steps=1, trial_dir="results/_offline_test").run_trial(7)
    check("多工具上限: 仅执行第一个调用", r["steps"] == 1 and len(r["actions"]) == 1 and r["actions"][0]["polar"] == "水" and r["stopped_reason"] == "max_steps")
    msgs = json.load(open(r["messages_path"], encoding="utf-8"))
    assistant = [m for m in msgs if m["role"] == "assistant"][0]
    ids = [b.get("id") for b in assistant["content"] if isinstance(b, dict) and b.get("type") == "tool_use"]
    check("多工具上限: 超限调用未进入对话历史", ids == ["toolu_1"])

if __name__ == "__main__":
    shutil.rmtree("results/_offline_test", ignore_errors=True)
    test_success_path()
    test_max_steps()
    test_duplicate_hint()
    test_no_tool_use()
    test_unknown_tool()
    test_system_prompt_override()
    test_tools_override()
    test_unsolvable_world()
    test_register_alias()
    test_register_dispatch()
    test_multi_tool_use()
    shutil.rmtree("results/_offline_test", ignore_errors=True)
    print("ALL PASS")
