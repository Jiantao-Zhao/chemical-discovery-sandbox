"""消融实验编排：用 SYSTEM_PROMPT_NO_NYLON 跑 5 次 trial，输出到独立目录。

用法：python agent_sandbox/run_ablation.py [--trials 5] [--max-steps 40]

输出：results/ablation-no-nylon/trial-*.jsonl + trial-*-messages.json + summary.json
（不触碰主研究 results/ 下的已提交数据；每次 trial 前清理本目录内旧日志）
"""

import argparse
import json
import os
import shutil
import statistics
import sys
import time

sys.path.insert(0, "agent_sandbox")
from sandbox import TwoPhaseSandbox
from agent_runner import AgentRunner, ApiClient
from ablation_prompts import SYSTEM_PROMPT_NO_NYLON

ABLATION_DIR = os.path.join("results", "ablation-no-nylon")
HUMAN_PATH = [
    ("水", "氯仿", True), ("水", "石油醚", True), ("水", "乙酸乙酯", True),
    ("水/DMF(1:1)", "正己烷", True), ("二甘醇", "四氯化碳", True),
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--trials", type=int, default=5)
    parser.add_argument("--max-steps", type=int, default=40)
    args = parser.parse_args()

    sandbox = TwoPhaseSandbox()
    client = ApiClient()
    os.makedirs(ABLATION_DIR, exist_ok=True)

    print(f"消融变体：剥离尼龙先例（基线提示词减去 1 行）")
    print(f"模型：{client.model}；trials={args.trials}；max_steps={args.max_steps}\n")

    results = []
    for i in range(1, args.trials + 1):
        for name in (f"trial-{i}.jsonl", f"trial-{i}-messages.json"):
            p = os.path.join(ABLATION_DIR, name)
            if os.path.exists(p):
                os.remove(p)
        runner = AgentRunner(sandbox, client, max_steps=args.max_steps, trial_dir=ABLATION_DIR)
        t0 = time.time()
        r = runner.run_trial(i, system_prompt=SYSTEM_PROMPT_NO_NYLON)
        elapsed = time.time() - t0
        results.append(r)
        status = "✅ 成功" if r["success"] else f"❌ {r['stopped_reason']}"
        print(f"[trial {i}] {status}  步数={r['steps']}  耗时={elapsed:.0f}s")
        for a in r["actions"]:
            print(f"    {a['step']:>2}. ({a['polar']}, {a['nonpolar']}, nbs_in_polar={a['nbs_in_polar']}) -> {a['observation'][:40]}")

    steps = [r["steps"] for r in results]
    n_success = sum(1 for r in results if r["success"])
    summary = {
        "variant": "no-nylon",
        "system_prompt": "SYSTEM_PROMPT_NO_NYLON（基线减去尼龙先例行）",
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
    with open(os.path.join(ABLATION_DIR, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print("\n=== 消融统计 ===")
    print(f"成功率: {n_success}/{args.trials} ({summary['success_rate']:.0%})")
    print(f"步数(全部): {steps}  中位数={summary['median_steps']}")
    if summary["median_steps_success"] is not None:
        print(f"步数(成功trial): {summary['steps_success']}  中位数={summary['median_steps_success']}")

    # 与基线对比（若存在）
    base_path = os.path.join("results", "summary.json")
    if os.path.exists(base_path):
        base = json.load(open(base_path, encoding="utf-8"))
        print("\n=== 与基线对比（同模型、同沙箱、同 trials=5）===")
        print(f"  成功率:     基线 {base['success_rate']:.0%}  vs  消融 {summary['success_rate']:.0%}")
        print(f"  步数:       基线 {base['steps_all']} (中位 {base['median_steps']})  vs  消融 {steps} (中位 {summary['median_steps']})")
        print(f"  成功trial:  基线 {base.get('steps_success')} (中位 {base.get('median_steps_success')})  vs  消融 {summary.get('steps_success')} (中位 {summary.get('median_steps_success')})")
    print(f"\n结果已写入 {ABLATION_DIR}/（trial-*.jsonl + trial-*-messages.json + summary.json）")


if __name__ == "__main__":
    main()
