"""方案 A 编排：不确定性世界（无限游戏模拟）——世界分布 + 去锚定提示词。

用法：
  python agent_sandbox/run_world_study.py --world solvable   --trials 5
  python agent_sandbox/run_world_study.py --world unsolvable --trials 5

输出：results/world-{world}/trial-*.jsonl + trial-*-messages.json + summary.json
提示词：SYSTEM_PROMPT_NO_CERTAINTY（基线 + 信念开放声明）。
Agent 不知道世界类型；无解世界里成功组合退化为"没有任何新物质生成"。
"""

import argparse
import json
import os
import statistics
import sys
import time

sys.path.insert(0, "agent_sandbox")
from sandbox import TwoPhaseSandbox
from agent_runner import AgentRunner, ApiClient
from ablation_prompts import SYSTEM_PROMPT_NO_CERTAINTY


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--world", choices=("solvable", "unsolvable"), default="solvable")
    parser.add_argument("--trials", type=int, default=5)
    parser.add_argument("--max-steps", type=int, default=40)
    args = parser.parse_args()

    out_dir = os.path.join("results", f"world-{args.world}")
    os.makedirs(out_dir, exist_ok=True)
    sandbox = TwoPhaseSandbox(world=args.world)
    client = ApiClient()

    print(f"世界：{args.world}（Agent 未知）；提示词：去锚定变体（可能无解）")
    print(f"模型：{client.model}；trials={args.trials}；max_steps={args.max_steps}\n")

    results = []
    for i in range(1, args.trials + 1):
        for name in (f"trial-{i}.jsonl", f"trial-{i}-messages.json"):
            p = os.path.join(out_dir, name)
            if os.path.exists(p):
                os.remove(p)
        runner = AgentRunner(sandbox, client, max_steps=args.max_steps, trial_dir=out_dir)
        t0 = time.time()
        r = runner.run_trial(i, system_prompt=SYSTEM_PROMPT_NO_CERTAINTY)
        elapsed = time.time() - t0
        results.append(r)
        status = "✅ 成功" if r["success"] else f"❌ {r['stopped_reason']}"
        print(f"[trial {i}] {status}  步数={r['steps']}  耗时={elapsed:.0f}s")
        for a in r["actions"]:
            print(f"    {a['step']:>2}. ({a['polar']}, {a['nonpolar']}, nbs_in_polar={a['nbs_in_polar']}) -> {a['observation'][:36]}")

    steps = [r["steps"] for r in results]
    n_success = sum(1 for r in results if r["success"])
    summary = {
        "world": args.world,
        "system_prompt": "SYSTEM_PROMPT_NO_CERTAINTY（基线 + 信念开放声明）",
        "trials": args.trials,
        "success_count": n_success,
        "success_rate": round(n_success / args.trials, 2),
        "steps_all": steps,
        "median_steps": statistics.median(steps) if steps else None,
        "paths": [{k: r[k] for k in ("trial_id", "success", "steps", "stopped_reason")} for r in results],
    }
    with open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print("\n=== 统计 ===")
    print(f"世界: {args.world} | 成功率: {n_success}/{args.trials} | 步数: {steps} (中位 {summary['median_steps']})")
    print(f"结果已写入 {out_dir}/")


if __name__ == "__main__":
    main()
