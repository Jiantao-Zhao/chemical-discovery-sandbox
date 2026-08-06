"""研究编排：跑 N 次 trial、统计步数分布、输出报告与人类路径对比。

用法：
  python agent_sandbox/run_study.py --trials 5              # 真实 API
  python agent_sandbox/run_study.py --trials 3 --offline    # ScriptedClient 演练编排
"""

import argparse
import json
import os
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

    results = []
    for i in range(1, args.trials + 1):
        if args.offline:
            # 每个 trial 新建 ScriptedClient，从头重放 2 元素脚本（避免跨 trial 共享导致步数统计失真）
            client = ScriptedClient(script)
        runner = AgentRunner(sandbox, client, max_steps=args.max_steps)
        t0 = time.time()
        trial_log = os.path.join("results", f"trial-{i}.jsonl")
        if os.path.exists(trial_log):
            os.remove(trial_log)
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
