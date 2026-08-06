"""Agent 循环：Anthropic 兼容端点工具调用循环 + 计步 + 日志。

- ApiClient：真实 API（urllib，零依赖），重试 3 次指数退避
- ScriptedClient：测试替身（按序返回脚本响应，耗尽后重复最后一个）
- AgentRunner.run_trial：完整 agent 循环，1 次 run_experiment 调用 = 1 步
"""

import json
import os
import time
import urllib.request

from sandbox import TwoPhaseSandbox
from system_prompt import SYSTEM_PROMPT, TOOL_DEFINITION

API_URL = os.environ.get("AGENT_API_URL", "https://api.deepseek.com/anthropic/v1/messages")
MODEL = os.environ.get("AGENT_MODEL", "deepseek-v4-flash")
MAX_TOKENS = 3000
RETRIES = 3
TIMEOUT = 300


class ApiClient:
    def __init__(self, api_url=API_URL, api_key=None, model=MODEL):
        self.api_url = api_url
        self.api_key = api_key or os.environ.get("ANTHROPIC_AUTH_TOKEN") or os.environ.get("DEEPSEEK_API_KEY")
        if not self.api_key:
            raise RuntimeError("缺少 API key：请设置 ANTHROPIC_AUTH_TOKEN 或 DEEPSEEK_API_KEY")
        self.model = model

    def send(self, messages, system, tools, max_tokens=MAX_TOKENS):
        payload = {"model": self.model, "max_tokens": max_tokens, "messages": messages}
        if system:
            payload["system"] = system
        if tools:
            payload["tools"] = tools
        headers = {"x-api-key": self.api_key, "anthropic-version": "2023-06-01",
                   "content-type": "application/json"}
        last_err = None
        for attempt in range(RETRIES):
            try:
                req = urllib.request.Request(self.api_url, data=json.dumps(payload).encode("utf-8"), headers=headers)
                with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except Exception as e:
                last_err = e
                time.sleep(2 ** (attempt + 1))
        raise RuntimeError(f"API 请求失败（重试 {RETRIES} 次后）: {last_err}")


class ScriptedClient:
    """测试替身：按序返回脚本响应，耗尽后重复最后一个。"""

    def __init__(self, script):
        self.script = script
        self.calls = 0

    def send(self, messages, system=None, tools=None, max_tokens=3000):
        self.calls += 1
        idx = min(self.calls - 1, len(self.script) - 1)
        return self.script[idx]


class AgentRunner:
    def __init__(self, sandbox, client, max_steps=40, trial_dir="results"):
        self.sandbox = sandbox
        self.client = client
        self.max_steps = max_steps
        self.trial_dir = trial_dir

    def run_trial(self, trial_id, system_prompt=None, tools=None):
        os.makedirs(self.trial_dir, exist_ok=True)
        if system_prompt is None:
            system_prompt = SYSTEM_PROMPT
        if tools is None:
            tools = [TOOL_DEFINITION]
        messages = [{"role": "user",
                     "content": "请开始你的实验。使用 run_experiment 工具；根据每次返回的观察调整策略，继续实验，直到你确信找到了能生成高分子聚合物的条件。"}]
        actions = []
        seen = []
        hint_sent = False
        no_tool_count = 0
        stopped_reason = "max_steps"
        log_path = os.path.join(self.trial_dir, f"trial-{trial_id}.jsonl")
        messages_path = os.path.join(self.trial_dir, f"trial-{trial_id}-messages.json")

        step = 0
        stalled = 0          # 连续"无实验步且无新溶剂名"轮数
        stall_rounds = 0     # 连续无实验步轮数（兜底上限）
        register_seen = set()
        while step < self.max_steps:
            prev_step = step
            prev_reg_count = len(register_seen)
            try:
                resp = self.client.send(messages, system_prompt, tools)
            except Exception as e:
                stopped_reason = "api_error"
                break
            thinking = ""
            tool_uses = []
            assistant_blocks = []
            room = self.max_steps - step
            for block in resp.get("content", []):
                t = block.get("type")
                if t == "thinking":
                    thinking = block.get("thinking", "")
                    assistant_blocks.append(block)
                elif t == "tool_use":
                    if len(tool_uses) < room:
                        tool_uses.append(block)
                        assistant_blocks.append(block)
                elif t == "text":
                    assistant_blocks.append(block)
            messages.append({"role": "assistant", "content": assistant_blocks})

            if not tool_uses:
                no_tool_count += 1
                if no_tool_count >= 2:
                    stopped_reason = "no_tool_use"
                    break
                messages.append({"role": "user", "content": "请继续用 run_experiment 工具进行实验。"})
                continue

            no_tool_count = 0
            result_blocks = []
            for tu in tool_uses:
                inp = tu.get("input") or {}
                name = tu.get("name", "")
                if name == "register_solvent":
                    # 方案 B：溶剂提议工具——不计步、不触发成功，单独记录
                    sname = str(inp.get("name", ""))
                    register_seen.add(sname)
                    if hasattr(self.sandbox, "register_solvent"):
                        obs = self.sandbox.register_solvent(sname)
                    else:
                        obs = "错误：本环境不支持 register_solvent 工具"
                    entry = {"step": step, "type": "register", "name": sname,
                             "observation": obs, "thinking": thinking,
                             "success": False, "hint_sent": False}
                    actions.append(entry)
                    with open(log_path, "a", encoding="utf-8") as f:
                        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
                    result_blocks.append({"type": "tool_result",
                                          "tool_use_id": tu.get("id"),
                                          "content": obs})
                    continue
                step += 1
                if name != "run_experiment":
                    result = {"success": False,
                              "observation": f"未知工具 {name}，请只使用 run_experiment",
                              "phases_separated": False, "error": True}
                else:
                    result = self.sandbox.run_experiment(
                        str(inp.get("polar_solvent", "")),
                        str(inp.get("nonpolar_solvent", "")),
                        bool(inp.get("nbs_in_polar", False)))

                action = (str(inp.get("polar_solvent", "")), str(inp.get("nonpolar_solvent", "")), bool(inp.get("nbs_in_polar", False)))
                seen.append(action)
                hint = ""
                this_hint = False
                if len(seen) >= 3 and len(set(seen[-3:])) == 1 and not hint_sent:
                    hint = "（提示：你已经连续三次尝试同一组合，请尝试不同的溶剂组合或改变 NBS 位置）"
                    hint_sent = True
                    this_hint = True
                obs = result["observation"] + hint

                entry = {"step": step, "type": "experiment", "polar": action[0],
                         "nonpolar": action[1], "nbs_in_polar": action[2],
                         "observation": obs, "thinking": thinking,
                         "success": result["success"], "hint_sent": this_hint}
                actions.append(entry)
                with open(log_path, "a", encoding="utf-8") as f:
                    f.write(json.dumps(entry, ensure_ascii=False) + "\n")

                # 端点在 assistant 回合后要求：同一回合全部 tool_use 的 tool_result
                # 必须打包在紧随其后的单条 user 消息里（不能每个 tool_use 一条 user 消息）
                result_blocks.append({"type": "tool_result",
                                      "tool_use_id": tu.get("id"),
                                      "content": obs})
                if result["success"]:
                    stopped_reason = "success"
                    break
            messages.append({"role": "user", "content": result_blocks})
            if stopped_reason == "success":
                break
            if step == prev_step:
                # 本轮没有实验步：模型可能在盘点试剂库（逐轮提议新溶剂名，真实
                # 化学家行为），也可能在打转。只有"连续 2 轮提议的全是旧名字"
                # 才算死循环（测试替身/API 退化场景）；新名字盘点给 30 轮兜底。
                stall_rounds += 1
                if len(register_seen) == prev_reg_count:
                    stalled += 1
                else:
                    stalled = 0
                if stalled >= 2 or stall_rounds >= 30:
                    stopped_reason = "stalled"
                    break

        with open(messages_path, "w", encoding="utf-8") as f:
            json.dump(messages, f, ensure_ascii=False, indent=2)

        # 计步口径：1 步 = 1 次 run_experiment（register_solvent 等准备动作不计步）
        return {"trial_id": trial_id, "success": stopped_reason == "success",
                "steps": sum(1 for a in actions if a.get("type") != "register"),
                "stopped_reason": stopped_reason,
                "actions": actions, "log_path": log_path, "messages_path": messages_path}
