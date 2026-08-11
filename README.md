# Chemical Discovery Sandbox

把化学论文里的**发现过程**编码成可交互的"世界沙箱"：AI Agent 带着"故事发生前已知的知识"进入沙箱，通过实验试错，重现论文里的每一步发现。

本项目以 **Zhao et al., *Science* 2024, *385*, 1354（Radical-mediated click-clip reactions）** 为研究对象——作者用 AI 试错从零发现"氧化 click（硫亚胺合成）+ 光致 clip（可逆剪断）"这一对正交反应。

## 核心思想

每个发现故事 = 一个世界：

```
docs/worlds/           # 世界定义（五要素：研究问题 / 隐藏真值 / 搜索空间 / 知识边界 / 成功判定）
agent_sandbox/worlds/  # 沙箱编码（规则层 + 知识层 + 人类路径）
```

- **知识边界**：Agent 只能看到"故事发生前已知的知识"，答案被抹去
- **隐藏真值**：沙箱返回真实实验观察，但从不泄露机理
- **四层反馈**：真值表 → 原理规则 → AI 裁判 → 人工裁决，覆盖 Agent 设计的一切实验
- **人类路径**：作者的真实步骤作为对比基准

## 世界一览

| 世界 | 内容 | 文档 |
|---|---|---|
| Chapter 0 | 课题起点：CP[6] + PTZ•+ 红色变淡（歧化） | `docs/worlds/chapter-0-seed-experiment.md` |
| World 1 | 氧化剂筛选——NBS 是"click"氧化剂 | `docs/worlds/world-1-oxidant-screening.md` |
| World 2 | 光致剪断（380 nm + Br⁻ + H₂O） | `docs/worlds/world-2-photoclip.md` |
| World 3 | click 机理——CP[6] 间接探测 PTZ²⁺（Michaelis-Menten 动力学 + 分子设计子任务） | `docs/worlds/world-3-click-mechanism.md` |
| World 4 | clip 机理——S-N 均裂 / 自由基对 / H₂O₂ | `docs/worlds/world-4-clip-mechanism.md` |
| World 5 | 氨基糖选择性——NBS→Selectfluor 换氧化剂推理 | `docs/worlds/world-5-aminosugar.md` |
| 反馈架构 | 四层确定性梯度 + AI 裁判（实验 / 分子设计双裁判） | `docs/worlds/feedback-fallback.md`、`docs/worlds/molecular-design-judge.md` |

## 快速开始

```bash
# 环境变量（任一 key）
export ANTHROPIC_AUTH_TOKEN="sk-..."     # 或 DEEPSEEK_API_KEY
export AGENT_API_URL="https://api.deepseek.com/anthropic/v1/messages"  # 可选
export AGENT_MODEL="deepseek-v4-flash"   # 可选

# 离线验证（不发 API）
python agent_sandbox/self_test.py
python agent_sandbox/offline_test.py

# 跑一项研究（5 次 trial）
python agent_sandbox/run_study.py --world interfacial --trials 5
python agent_sandbox/run_study.py --world open-solvents --trials 5
```

输出：`summary.json`（成功率/步数统计）+ `trial-*.jsonl`（含每步 thinking 痕迹）+ `trial-*-messages.json`。详见 [`docs/WORKFLOWS.md`](docs/WORKFLOWS.md)。

## 目录结构

```
agent_sandbox/    # 沙箱框架（runner + 世界编码 + 测试）
docs/worlds/      # 世界定义（研究问题/真值/搜索空间/知识边界/成功判定）
docs/             # Workflows、设计文档、分析报告
results/          # 已提交的复现实验数据（各 5 次 trial）
```

## 引用

```bibtex
@article{zhao2024radical,
  title={Radical-mediated click-clip reactions},
  author={Zhao, Jiantao and others},
  journal={Science},
  volume={385},
  pages={1354},
  year={2024}
}
```

## 许可

本项目为研究性质代码，暂未指定开源许可证。使用时请引用上述论文。
