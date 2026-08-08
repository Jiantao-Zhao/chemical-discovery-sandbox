"""通用 Agent 执行层：消息循环 + 工具转发 + 计步 + 日志。

完全不知道世界细节——世界通过 sandbox 对象注入：
  sandbox.tools          → 工具定义列表（传给 LLM）
  sandbox.system_prompt  → 系统提示词
  sandbox.dispatch(name, args) → 执行工具，返回 {observation, success, error}
  sandbox.human_path     → 人类路径（可选，None=不适用）

计步语义：dispatch 返回 success=True 时计为成功步；
计步口径遵循 Anthropic 端点习惯（1 次 run_experiment = 1 步）。
"""

import json
import os
import time
import urllib.request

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
        if system: payload["system"] = system
        if tools:  payload["tools"] = tools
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
        return self.script[min(self.calls - 1, len(self.script) - 1)]


def _fingerprint(tool_name, args):
    """工具调用的输入指纹，用于重复检测与 stall guard。"""
    return json.dumps([tool_name, args], sort_keys=True, ensure_ascii=False)


class AgentRunner:
    """通用执行器：接收 sandbox（世界），跑 trial 循环。"""

    def __init__(self, sandbox, client, max_steps=40, trial_dir="results"):
        self.sandbox = sandbox
        self.client = client
        self.max_steps = max_steps
        self.trial_dir = trial_dir

    def run_trial(self, trial_id, system_prompt=None, tools=None):
        os.makedirs(self.trial_dir, exist_ok=True)
        if system_prompt is None:
            system_prompt = self.sandbox.system_prompt
        if tools is None:
            tools = self.sandbox.tools

        messages = [{"role": "user",
                     "content": "请开始你的实验。使用 run_experiment 工具；根据每次返回的观察调整策略，继续实验，直到你确信找到了能生成高分子聚合物的条件。"}]
        actions = []
        seen_fps = []          # 仅计步工具的指纹序列（用于重复提示）
        all_fps = set()        # 全部工具指纹（用于 stall guard）
        hint_sent = False
        no_tool_count = 0
        stopped_reason = "max_steps"
        log_path = os.path.join(self.trial_dir, f"trial-{trial_id}.jsonl")
        msg_path = os.path.join(self.trial_dir, f"trial-{trial_id}-messages.json")

        step = 0
        stalled = 0
        stall_rounds = 0
        prev_fp_count = 0
        while step < self.max_steps:
            prev_step = step
            prev_fp_count = len(all_fps)
            try:
                resp = self.client.send(messages, system_prompt, tools)
            except Exception:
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
                name = tu.get("name", "")
                inp = tu.get("input") or {}

                # 执行（sandbox.dispatch 是唯一接口）
                result = self.sandbox.dispatch(name, inp)
                obs = result.get("observation", "")
                is_success = result.get("success", False)
                is_error = result.get("error", False)

                fp = _fingerprint(name, inp)
                all_fps.add(fp)

                # 计步：dispatch 返回 step=False 时不消耗实验配额
                counts_as_step = result.get("step", not is_error)
                if counts_as_step:
                    step += 1
                    seen_fps.append(fp)

                # 重复提示（连续 3 步相同计步调用）
                hint = ""
                this_hint = False
                if len(seen_fps) >= 3 and len(set(seen_fps[-3:])) == 1 and not hint_sent:
                    hint = "（提示：你已经连续三次尝试同一组合，请尝试不同的溶剂组合或改变 NBS 位置）"
                    hint_sent = True
                    this_hint = True
                obs += hint

                entry = {"step": step, "tool": name, "observation": obs,
                         "thinking": thinking, "success": is_success,
                         "hint_sent": this_hint, "error": is_error}
                # 保留旧字段（向后兼容，供分析工具直接读取）
                entry.update({k: v for k, v in inp.items() if k not in entry})
                actions.append(entry)
                with open(log_path, "a", encoding="utf-8") as f:
                    f.write(json.dumps(entry, ensure_ascii=False) + "\n")

                result_blocks.append({"type": "tool_result",
                                      "tool_use_id": tu.get("id"),
                                      "content": obs})
                if is_success:
                    stopped_reason = "success"
                    break

            messages.append({"role": "user", "content": result_blocks})
            if stopped_reason == "success":
                break
            if step == prev_step:
                stall_rounds += 1
                if len(all_fps) == prev_fp_count:
                    stalled += 1
                else:
                    stalled = 0
                if stalled >= 2 or stall_rounds >= 30:
                    stopped_reason = "stalled"
                    break

        with open(msg_path, "w", encoding="utf-8") as f:
            json.dump(messages, f, ensure_ascii=False, indent=2)

        return {"trial_id": trial_id, "success": stopped_reason == "success",
                "steps": step, "stopped_reason": stopped_reason,
                "actions": actions, "log_path": log_path, "messages_path": msg_path}
