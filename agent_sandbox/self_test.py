"""沙箱规则自测 + 提示词知识边界（无 I/O，不发 API）。

运行：python agent_sandbox/self_test.py"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from worlds.interfacial import TwoPhaseSandbox, POLAR, NONPOLAR, SYSTEM_PROMPT, TOOL_DEF

s = TwoPhaseSandbox()

def check(name, cond):
    if not cond:
        print(f"FAIL: {name}"); sys.exit(1)
    print(f"PASS: {name}")

def test_rules():
    r = s.dispatch("run_experiment", {"polar_solvent": "水", "nonpolar_solvent": "氯仿", "nbs_in_polar": True})
    check("水+氯仿 无反应", (not r["success"]) and "没有任何新物质生成" in r["observation"])
    r = s.dispatch("run_experiment", {"polar_solvent": "水/DMF(1:1)", "nonpolar_solvent": "正己烷", "nbs_in_polar": True})
    check("水/DMF+正己烷 小分子氧化物", (not r["success"]) and "小分子氧化物" in r["observation"])
    for pol in ("DMF", "DMSO", "乙腈"):
        r = s.dispatch("run_experiment", {"polar_solvent": pol, "nonpolar_solvent": "正己烷", "nbs_in_polar": True})
        check(f"{pol}+正己烷 变红+小分子", (not r["success"]) and "变红" in r["observation"])
    for npol in ("四氯化碳", "正己烷", "石油醚"):
        r = s.dispatch("run_experiment", {"polar_solvent": "二甘醇", "nonpolar_solvent": npol, "nbs_in_polar": True})
        check(f"二甘醇+{npol} 成功", r["success"] and "高分子聚合物" in r["observation"])
    for npol in ("乙醚", "甲苯"):
        r = s.dispatch("run_experiment", {"polar_solvent": "二甘醇", "nonpolar_solvent": npol, "nbs_in_polar": True})
        check(f"二甘醇+{npol} 无反应", (not r["success"]) and "没有任何新物质生成" in r["observation"])
    r = s.dispatch("run_experiment", {"polar_solvent": "DMF", "nonpolar_solvent": "氯仿", "nbs_in_polar": True})
    check("DMF+氯仿 混溶", (not r["success"]) and "完全互溶" in r["observation"])
    r = s.dispatch("run_experiment", {"polar_solvent": "二甘醇", "nonpolar_solvent": "四氯化碳", "nbs_in_polar": False})
    check("NBS 错位 溴代", (not r["success"]) and "溴代" in r["observation"])
    r = s.dispatch("run_experiment", {"polar_solvent": "甘油", "nonpolar_solvent": "正己烷", "nbs_in_polar": True})
    check("非法溶剂 error", r["error"])

    successes = []
    for p in POLAR:
        for n in NONPOLAR:
            for nbs in (True, False):
                r = s.dispatch("run_experiment", {"polar_solvent": p, "nonpolar_solvent": n, "nbs_in_polar": nbs})
                if r["success"]: successes.append((p, n, nbs))
    check("全空间 恰 3 成功", sorted(successes) == sorted([
        ("二甘醇", "四氯化碳", True), ("二甘醇", "正己烷", True), ("二甘醇", "石油醚", True)]))
    print(f"INFO: 分相组合数 = {s.search_space_size()} / {len(POLAR)*len(NONPOLAR)}")

    # unsolvable world
    su = TwoPhaseSandbox(world_type="unsolvable")
    r = su.dispatch("run_experiment", {"polar_solvent": "二甘醇", "nonpolar_solvent": "四氯化碳", "nbs_in_polar": True})
    check("无解世界: 成功退化为中性失败", (not r["success"]) and r["observation"] == "界面处没有任何新物质生成")

def test_prompts():
    from prompts import remove_nylon, add_disclaimer
    no_nylon = remove_nylon(SYSTEM_PROMPT)
    check("remove_nylon: 不含尼龙", "尼龙的合成" not in no_nylon)
    check("remove_nylon: 不同于基线", no_nylon != SYSTEM_PROMPT)
    disc = add_disclaimer(SYSTEM_PROMPT)
    check("add_disclaimer: 含声明", "可能根本不存在" in disc)
    check("add_disclaimer: 包含基线", SYSTEM_PROMPT in disc)

def test_knowledge_boundary():
    """提示词知识边界：含常识，不含规则/结果。"""
    required = ["NBS", "溴代", "尼龙", "硫亚胺", "run_experiment", "40", "二甘醇"]
    for item in required:
        check(f"提示词包含 {item}", item in SYSTEM_PROMPT)
    forbidden = ["分相", "混溶", "小分子", "氧化物", "DOSY"]
    for item in forbidden:
        check(f"提示词不含 {item}", item not in SYSTEM_PROMPT)
    schema = TOOL_DEF["input_schema"]
    check("工具枚举极性", schema["properties"]["polar_solvent"]["enum"] == POLAR)
    check("工具枚举非极性", schema["properties"]["nonpolar_solvent"]["enum"] == NONPOLAR)
    check("工具必填字段", schema["required"] == ["polar_solvent", "nonpolar_solvent", "nbs_in_polar"])

def test_open_solvents():
    from worlds.open_solvents import OpenSolventSandbox, SYSTEM_PROMPT as OS_PROMPT
    sb = OpenSolventSandbox()
    r1 = sb.dispatch("register_solvent", {"name": "N,N-二甲基甲酰胺"})
    check("开放: 中文别名收录为 DMF", "已收录：DMF" in r1["observation"])
    r2 = sb.dispatch("register_solvent", {"name": "二甲基亚砜"})
    check("开放: 别名收录为 DMSO", "已收录：DMSO" in r2["observation"])
    r3 = sb.dispatch("run_experiment", {"polar_solvent": "dimethyl sulfoxide", "nonpolar_solvent": "正己烷", "nbs_in_polar": True})
    check("开放: 英文别名解析", r3["success"] is False and "变红" in r3["observation"])
    r4 = sb.dispatch("register_solvent", {"name": "二甘醇"})
    check("开放: 二甘醇别名收录", "已收录：二甘醇" in r4["observation"])
    r5 = sb.dispatch("run_experiment", {"polar_solvent": "二甘醇", "nonpolar_solvent": "四氯化碳", "nbs_in_polar": True})
    check("开放: 二甘醇+CCl4 成功", r5["success"])
    # 泄漏检查已在 open_solvents.py import 时触发 assert

if __name__ == "__main__":
    test_rules(); test_prompts(); test_knowledge_boundary(); test_open_solvents()
    print("ALL PASS")
