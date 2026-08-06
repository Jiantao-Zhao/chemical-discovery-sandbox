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
