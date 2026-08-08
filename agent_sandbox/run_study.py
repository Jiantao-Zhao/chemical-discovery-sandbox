"""统一研究编排：一键跑任意世界 + 任意提示词变体。

用法：
  python agent_sandbox/run_study.py --world interfacial --trials 5
  python agent_sandbox/run_study.py --world interfacial --prompt no-nylon --trials 5
  python agent_sandbox/run_study.py --world interfacial --prompt no-certainty --world-type unsolvable
  python agent_sandbox/run_study.py --world open-solvents --trials 5
  python agent_sandbox/run_study.py --world interfacial --trials 3 --offline

输出目录（历史兼容，已有结果数据在 results/ 不覆盖）：
  interfacial + baseline        → results/
  interfacial + no-nylon        → results/ablation-no-nylon/
  interfacial + no-certainty    → results/world-{world_type}/
  open-solvents                 → results/open-solvents/
  其他组合                      → results/_custom/{world}-{prompt}-{world_type}/
"""

import argparse
import json
import os
import statistics
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from runner import AgentRunner, ApiClient, ScriptedClient
from prompts import remove_nylon, add_disclaimer

# ── 世界注册表（一行注册一个新世界） ──
from worlds.interfacial import TwoPhaseSandbox, HUMAN_PATH as _HP_IF
from worlds.open_solvents import OpenSolventSandbox

WORLDS = {
    "interfacial": {
        "make": lambda wt="solvable": TwoPhaseSandbox(world_type=wt),
        "name": "interfacial-polymerization",
        "description": "两相界面聚合（Fig.6）",
        "human_path": _HP_IF,
    },
    "open-solvents": {
        "make": lambda wt=None: OpenSolventSandbox(),
        "name": "open-solvents",
        "description": "开放溶剂空间（Agent 自发提议溶剂）",
        "human_path": None,
    },
}

# ── 输出目录映射（历史兼容） ──
def _out_dir(world, prompt, world_type):
    if world == "interfacial":
        if prompt == "baseline":      return "results"
        if prompt == "no-nylon":      return "results/ablation-no-nylon"
        if prompt == "no-certainty":  return f"results/world-{world_type}"
    if world == "open-solvents":
        return "results/open-solvents"
    # 未知组合：隔离目录
    wt = world_type or "default"
    return f"results/_custom/{world}-{prompt}-{wt}"


def _build_prompt(sandbox, prompt_name):
    """纯函数变换：基线 → 变体。"""
    base = sandbox.system_prompt
    if prompt_name == "no-nylon":
        return remove_nylon(base)
    if prompt_name == "no-certainty":
        return add_disclaimer(base)
    return base  # baseline


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--world", choices=list(WORLDS), default="interfacial")
    parser.add_argument("--prompt", choices=["baseline", "no-nylon", "no-certainty"], default="baseline")
    parser.add_argument("--world-type", choices=["solvable", "unsolvable"], default="solvable")
    parser.add_argument("--trials", type=int, default=5)
    parser.add_argument("--max-steps", type=int, default=40)
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--out-dir", default=None, help="覆盖默认输出目录（测试/演练用）")
    args = parser.parse_args()

    wc = WORLDS[args.world]
    sandbox = wc["make"](args.world_type if args.world == "interfacial" else None)
    system_prompt = _build_prompt(sandbox, args.prompt)
    tools = sandbox.tools
    out_dir = args.out_dir or _out_dir(args.world, args.prompt, args.world_type)
    os.makedirs(out_dir, exist_ok=True)

    if args.offline:
        # 离线脚本：2 步直达成功（interfacial）/ register+实验（open-solvents）
        if args.world == "open-solvents":
            script = [
                {"content": [
                    {"type": "tool_use", "id": "r1", "name": "register_solvent", "input": {"name": "二甘醇"}},
                    {"type": "tool_use", "id": "t1", "name": "run_experiment",
                     "input": {"polar_solvent": "二甘醇", "nonpolar_solvent": "四氯化碳", "nbs_in_polar": True}},
                ]},
            ]
        else:
            script = [
                {"content": [{"type": "tool_use", "id": "t1", "name": "run_experiment",
                              "input": {"polar_solvent": "水", "nonpolar_solvent": "氯仿", "nbs_in_polar": True}}]},
                {"content": [{"type": "tool_use", "id": "t2", "name": "run_experiment",
                              "input": {"polar_solvent": "二甘醇", "nonpolar_solvent": "四氯化碳", "nbs_in_polar": True}}]},
            ]
        client = ScriptedClient(script)
    else:
        client = ApiClient()

    wtype_str = f" world_type={args.world_type}" if args.world == "interfacial" else ""
    print(f"世界：{wc['name']} ({wc['description']}){wtype_str}")
    print(f"提示词：{args.prompt}  模型：{getattr(client, 'model', 'scripted')}  trials={args.trials}  max_steps={args.max_steps}")
    print(f"输出：{out_dir}/\n")

    results = []
    for i in range(1, args.trials + 1):
        if args.offline and args.world == "open-solvents":
            client = ScriptedClient(script)  # 每个 trial 新 client
        elif args.offline:
            client = ScriptedClient(script)
        # 清理旧 trial 日志（jsonl + messages）
        for fname in (f"trial-{i}.jsonl", f"trial-{i}-messages.json"):
            p = os.path.join(out_dir, fname)
            if os.path.exists(p):
                os.remove(p)
        runner = AgentRunner(sandbox, client, max_steps=args.max_steps, trial_dir=out_dir)
        t0 = time.time()
        r = runner.run_trial(i, system_prompt=system_prompt, tools=tools)
        elapsed = time.time() - t0
        results.append(r)
        status = "✅ 成功" if r["success"] else f"❌ {r['stopped_reason']}"
        print(f"[trial {i}] {status}  步数={r['steps']}  耗时={elapsed:.0f}s")
        for a in r["actions"]:
            tool = a.get("tool", "?")
            if tool == "register_solvent":
                print(f"    REG: {a.get('name','')} -> {a['observation'][:44]}")
            else:
                polar = a.get("polar_solvent", "?")
                nonp = a.get("nonpolar_solvent", "?")
                nbs = a.get("nbs_in_polar", "?")
                print(f"    {a['step']:>2}. ({polar}, {nonp}, nbs_in_polar={nbs}) -> {a['observation'][:40]}")

    # ── summary ──
    steps = [r["steps"] for r in results]
    n_success = sum(1 for r in results if r["success"])
    s_ok = [s for s, r in zip(steps, results) if r["success"]]
    summary = {
        "world": wc["name"],
        "prompt": args.prompt,
        "world_type": args.world_type if args.world == "interfacial" else None,
        "trials": args.trials,
        "success_count": n_success,
        "success_rate": round(n_success / args.trials, 2),
        "steps_all": steps,
        "steps_success": s_ok,
        "median_steps": statistics.median(steps) if steps else None,
        "median_steps_success": statistics.median(s_ok) if s_ok else None,
        "paths": [{k: r[k] for k in ("trial_id", "success", "steps", "stopped_reason")} for r in results],
        "config": {
            "model": getattr(client, "model", "scripted"),
            "api_url": getattr(client, "api_url", "scripted"),
            "command": " ".join(sys.argv),
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        },
    }
    hp = wc.get("human_path")
    if hp:
        summary["human_path"] = hp
        summary["human_path_steps"] = len(hp)

    # 开放溶剂专属：二甘醇自发提议跟踪
    if args.world == "open-solvents":
        from worlds.open_solvents import _SUCCESS_POLAR
        diglyme = []
        for r in results:
            first = next((a for a in r["actions"] if a.get("tool") == "register_solvent"
                          and a.get("name") == _SUCCESS_POLAR), None)
            used = any(a.get("polar_solvent") == _SUCCESS_POLAR for a in r["actions"])
            diglyme.append({"trial": r["trial_id"],
                            "first_register_step": first.get("step") if first else None,
                            "used_in_experiment": used})
        summary["diglyme_first_register"] = diglyme

    with open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print(f"\n=== {"="*20} ===")
    print(f"成功率: {n_success}/{args.trials} ({summary['success_rate']:.0%})")
    print(f"步数(全部): {steps}  中位数={summary['median_steps']}")
    if s_ok:
        print(f"步数(成功): {s_ok}  中位数={summary['median_steps_success']}")
    if hp:
        print(f"人类路径: {len(hp)} 步 → {hp[-1]}")
    if args.world == "open-solvents":
        print(f"二甘醇自发提议: {summary['diglyme_first_register']}")
    print(f"结果 → {out_dir}/")


if __name__ == "__main__":
    main()
