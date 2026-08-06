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
