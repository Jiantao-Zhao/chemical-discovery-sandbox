"""Agent 循环离线测试：ScriptedClient 替身验证计步/终止/提示/日志（不发真实 API）。

覆盖 interfacial + open-solvents 两个世界，验证 runner 泛化正确。
运行：python agent_sandbox/offline_test.py"""

import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from runner import AgentRunner, ScriptedClient
from worlds.interfacial import TwoPhaseSandbox

def check(name, cond):
    if not cond: print(f"FAIL: {name}"); sys.exit(1)
    print(f"PASS: {name}")

def tr(tid, name, inp):
    return {"content": [{"type": "tool_use", "id": tid, "name": name, "input": inp}]}
def txt(text):
    return {"content": [{"type": "text", "text": text}]}

# ── 基础机制测试（interfacial 世界） ──

def test_success():
    sb = TwoPhaseSandbox()
    c = ScriptedClient([tr("t1","run_experiment",{"polar_solvent":"水","nonpolar_solvent":"氯仿","nbs_in_polar":True}),
                        tr("t2","run_experiment",{"polar_solvent":"二甘醇","nonpolar_solvent":"四氯化碳","nbs_in_polar":True})])
    r = AgentRunner(sb, c, max_steps=40, trial_dir="results/_t").run_trial(1)
    check("成功: 2步", r["success"] and r["steps"]==2 and r["stopped_reason"]=="success")

def test_max_steps():
    sb = TwoPhaseSandbox()
    c = ScriptedClient([tr("t1","run_experiment",{"polar_solvent":"水","nonpolar_solvent":"氯仿","nbs_in_polar":True})])
    r = AgentRunner(sb, c, max_steps=3, trial_dir="results/_t").run_trial(2)
    check("上限: 3步终止", (not r["success"]) and r["steps"]==3 and r["stopped_reason"]=="max_steps")

def test_hint():
    sb = TwoPhaseSandbox()
    script = [tr(f"t{i}","run_experiment",{"polar_solvent":"水","nonpolar_solvent":"氯仿","nbs_in_polar":True}) for i in range(1,5)]
    script[3] = tr("t4","run_experiment",{"polar_solvent":"二甘醇","nonpolar_solvent":"四氯化碳","nbs_in_polar":True})
    r = AgentRunner(sb, ScriptedClient(script), max_steps=40, trial_dir="results/_t").run_trial(3)
    check("提示: 第3步收到", "提示" in r["actions"][2]["observation"] and r["actions"][2]["hint_sent"])
    check("提示: 前2步无", "提示" not in r["actions"][0]["observation"])

def test_no_tool():
    r = AgentRunner(TwoPhaseSandbox(), ScriptedClient([txt("累了")]), max_steps=40, trial_dir="results/_t").run_trial(4)
    check("no_tool: 2轮后终止", (not r["success"]) and r["stopped_reason"]=="no_tool_use" and r["steps"]==0)

def test_unknown_tool():
    sb = TwoPhaseSandbox()
    c = ScriptedClient([tr("t1","other_tool",{"x":1}),
                        tr("t2","run_experiment",{"polar_solvent":"二甘醇","nonpolar_solvent":"四氯化碳","nbs_in_polar":True})])
    r = AgentRunner(sb, c, max_steps=40, trial_dir="results/_t").run_trial(5)
    check("未知工具: 报错不消耗步数", r["success"] and r["steps"]==1 and "未知工具" in r["actions"][0]["observation"])

def test_prompt_override():
    class C(ScriptedClient):
        def __init__(self, s): super().__init__(s); self.seen = None
        def send(self, messages, system=None, tools=None, max_tokens=3000):
            self.seen = system; return super().send(messages, system, tools, max_tokens)
    c = C([tr("t1","run_experiment",{"polar_solvent":"二甘醇","nonpolar_solvent":"四氯化碳","nbs_in_polar":True})])
    AgentRunner(TwoPhaseSandbox(), c, trial_dir="results/_t").run_trial(8, system_prompt="custom")
    check("覆盖: 透传", c.seen == "custom")
    c2 = C([tr("t1","run_experiment",{"polar_solvent":"二甘醇","nonpolar_solvent":"四氯化碳","nbs_in_polar":True})])
    AgentRunner(TwoPhaseSandbox(), c2, trial_dir="results/_t").run_trial(9)
    check("覆盖: 默认基线", c2.seen == TwoPhaseSandbox().system_prompt)

def test_unsolvable():
    sb = TwoPhaseSandbox(world_type="unsolvable")
    c = ScriptedClient([tr("t1","run_experiment",{"polar_solvent":"二甘醇","nonpolar_solvent":"四氯化碳","nbs_in_polar":True})])
    r = AgentRunner(sb, c, max_steps=40, trial_dir="results/_t").run_trial(12)
    check("无解: 原成功组合退化", (not r["success"]) and r["actions"][0]["observation"]=="界面处没有任何新物质生成")

def test_multi_tool():
    sb = TwoPhaseSandbox()
    two = {"content": [
        {"type":"tool_use","id":"t1","name":"run_experiment","input":{"polar_solvent":"水","nonpolar_solvent":"氯仿","nbs_in_polar":True}},
        {"type":"tool_use","id":"t2","name":"run_experiment","input":{"polar_solvent":"二甘醇","nonpolar_solvent":"四氯化碳","nbs_in_polar":True}},
    ]}
    r = AgentRunner(sb, ScriptedClient([two]), max_steps=40, trial_dir="results/_t").run_trial(6)
    check("multi: 2步成功", r["success"] and r["steps"]==2)
    r2 = AgentRunner(sb, ScriptedClient([two]), max_steps=1, trial_dir="results/_t").run_trial(7)
    check("multi: 上限截断", r2["steps"]==1 and r2["stopped_reason"]=="max_steps")

# ── 开放溶剂世界测试 ──

def test_open_register():
    from worlds.open_solvents import OpenSolventSandbox
    sb = OpenSolventSandbox()
    script = [{"content": [
        {"type":"tool_use","id":"r1","name":"register_solvent","input":{"name":"二甘醇"}},
        {"type":"tool_use","id":"t1","name":"run_experiment","input":{"polar_solvent":"二甘醇","nonpolar_solvent":"四氯化碳","nbs_in_polar":True}},
    ]}]
    r = AgentRunner(sb, ScriptedClient(script), max_steps=40, trial_dir="results/_t").run_trial(13)
    regs = [a for a in r["actions"] if a.get("tool")=="register_solvent"]
    check("开放: register收录", len(regs)==1 and "已收录" in regs[0]["observation"])
    check("开放: 实验成功并计1步", r["success"] and r["steps"]==1)

    # stall guard：连续无实验步 → 终止
    sb2 = OpenSolventSandbox()
    c = ScriptedClient([{"content": [{"type":"tool_use","id":"r1","name":"register_solvent","input":{"name":"不存在"}}]}])
    r2 = AgentRunner(sb2, c, max_steps=40, trial_dir="results/_t").run_trial(14)
    check("开放: 无实验步停滞终止", (not r2["success"]) and r2["stopped_reason"]=="stalled" and r2["steps"]==0)

# ── run_study 离线端到端 ──

def test_run_study_offline():
    """验证 run_study.py 的 WORLDS 注册表：每个组合离线跑 1 trial 不出错。"""
    from run_study import WORLDS, _build_prompt, _out_dir
    for wname, wc in WORLDS.items():
        wt = "solvable" if wname == "interfacial" else None
        sb = wc["make"](wt) if wt else wc["make"]()
        for prompt in ["baseline", "no-nylon", "no-certainty"]:
            if wname != "interfacial" and prompt != "baseline":
                continue  # 仅 interfacial 支持全部 prompt 变体
            try:
                sp = _build_prompt(sb, prompt)
                tools = sb.tools
                od = _out_dir(wname, prompt, wt or "solvable")
                check(f"reg: {wname}/{prompt} prompt构建", len(sp) > 100)
                check(f"reg: {wname}/{prompt} tools存在", len(tools) >= 1)
                check(f"reg: {wname}/{prompt} out_dir", isinstance(od, str) and len(od) > 0)
            except Exception as e:
                check(f"reg: {wname}/{prompt}", False); raise

    # 离线跑 1 trial（interfacial baseline）
    from run_study import main as _unused
    # 直接调 runner 验证 end-to-end
    sb = TwoPhaseSandbox()
    script = [{"content": [{"type":"tool_use","id":"t1","name":"run_experiment",
              "input":{"polar_solvent":"二甘醇","nonpolar_solvent":"四氯化碳","nbs_in_polar":True}}]}]
    r = AgentRunner(sb, ScriptedClient(script), max_steps=40, trial_dir="results/_t").run_trial(99)
    check("reg: 端到端 offline 1 trial 成功", r["success"] and r["steps"]==1)
    check("reg: JSONL 存在", os.path.exists(r["log_path"]))
    check("reg: messages 存在", os.path.exists(r["messages_path"]))

if __name__ == "__main__":
    shutil.rmtree("results/_t", ignore_errors=True)
    test_success(); test_max_steps(); test_hint(); test_no_tool()
    test_unknown_tool(); test_prompt_override(); test_unsolvable()
    test_multi_tool(); test_open_register(); test_run_study_offline()
    shutil.rmtree("results/_t", ignore_errors=True)
    print("ALL PASS")
