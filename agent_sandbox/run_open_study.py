"""方案 B 编排：开放溶剂空间——模型自发提议极性溶剂（含"能否想到二甘醇"）。

用法：python agent_sandbox/run_open_study.py [--trials 5] [--max-steps 40]

输出：results/open-solvents/trial-*.jsonl + trial-*-messages.json + summary.json
提示词：SYSTEM_PROMPT_OPEN_SOLVENTS（类别目录，不给成员名）
工具：register_solvent（提议溶剂，不计步）+ run_experiment（开放极性输入，计步）
"""

import argparse
import json
import os
import statistics
import sys
import time

sys.path.insert(0, "agent_sandbox")
from agent_runner import AgentRunner, ApiClient
from open_solvents import (OpenSolventSandbox, OPEN_TOOLS,
                           SYSTEM_PROMPT_OPEN_SOLVENTS, SUCCESS_POLAR)

OUT_DIR = os.path.join("results", "open-solvents")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--trials", type=int, default=5)
    parser.add_argument("--max-steps", type=int, default=40)
    args = parser.parse_args()

    os.makedirs(OUT_DIR, exist_ok=True)
    sandbox = OpenSolventSandbox()
    client = ApiClient()

    print(f"方案 B：开放溶剂空间（极性名单隐藏，需 register_solvent 提议）")
    print(f"模型：{client.model}；trials={args.trials}；max_steps={args.max_steps}\n")

    results = []
    for i in range(1, args.trials + 1):
        for name in (f"trial-{i}.jsonl", f"trial-{i}-messages.json"):
            p = os.path.join(OUT_DIR, name)
            if os.path.exists(p):
                os.remove(p)
        runner = AgentRunner(sandbox, client, max_steps=args.max_steps, trial_dir=OUT_DIR)
        t0 = time.time()
        r = runner.run_trial(i, system_prompt=SYSTEM_PROMPT_OPEN_SOLVENTS, tools=OPEN_TOOLS)
        elapsed = time.time() - t0
        results.append(r)
        status = "✅ 成功" if r["success"] else f"❌ {r['stopped_reason']}"
        print(f"[trial {i}] {status}  步数={r['steps']}  耗时={elapsed:.0f}s")
        for a in r["actions"]:
            if a.get("type") == "register":
                print(f"    REGISTER: {a['name']} -> {a['observation'][:44]}")
            else:
                print(f"    {a['step']:>2}. ({a['polar']}, {a['nonpolar']}, nbs_in_polar={a['nbs_in_polar']}) -> {a['observation'][:36]}")

    steps = [r["steps"] for r in results]
    n_success = sum(1 for r in results if r["success"])
    # 关键指标：每 trial 是否自发提议了目标溶剂（二甘醇）及其时机
    diglyme_trials = []
    for r in results:
        first = next((a for a in r["actions"] if a.get("type") == "register" and a.get("name") == SUCCESS_POLAR), None)
        exp_ok = any(a.get("polar") == SUCCESS_POLAR for a in r["actions"] if a.get("type") == "experiment")
        diglyme_trials.append({"trial": r["trial_id"], "first_register_step": first.get("step") if first else None,
                               "used_in_experiment": exp_ok})
    summary = {
        "variant": "open-solvents",
        "system_prompt": "SYSTEM_PROMPT_OPEN_SOLVENTS（类别目录，不给成员名）",
        "tools": ["register_solvent（不计步）", "run_experiment（开放极性输入，计步）"],
        "trials": args.trials,
        "success_count": n_success,
        "success_rate": round(n_success / args.trials, 2),
        "steps_all": steps,
        "median_steps": statistics.median(steps) if steps else None,
        "diglyme_first_register": diglyme_trials,
        "paths": [{k: r[k] for k in ("trial_id", "success", "steps", "stopped_reason")} for r in results],
    }
    with open(os.path.join(OUT_DIR, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print("\n=== 统计 ===")
    print(f"成功率: {n_success}/{args.trials} | 步数: {steps} (中位 {summary['median_steps']})")
    print(f"二甘醇自发提议: {[d for d in diglyme_trials]}")
    print(f"结果已写入 {OUT_DIR}/")


if __name__ == "__main__":
    main()
