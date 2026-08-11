"""用 MiMo V2.5 API 阅读并分析论文中的发现故事（用于构建沙箱世界）。

PDF 先转 PNG（pdftoppm）再以多模态 image_url 发送。
端点：https://api.xiaomimimo.com/v1 （OpenAI 兼容，api-key 鉴权）
模型：mimo-v2.5-pro（原生多模态，支持图片理解）

输出：results/_paper_analysis.md（MIMO 的完整分析）
"""

import base64
import glob
import json
import os
import subprocess
import sys
import urllib.request
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF_PATH = os.path.join(ROOT, "Zhao 等 - 2024 - Radical-mediated click-clip reactions.pdf")
OUT_PATH = os.path.join(ROOT, "results", "_paper_analysis.md")

API_URL = "https://api.xiaomimimo.com/v1/chat/completions"
API_KEY = os.environ.get("MIMO_API_KEY")  # 从环境变量/.env 读取，勿硬编码
MODEL = os.environ.get("MIMO_MODEL", "mimo-v2.5")  # mimo-v2.5 支持图片输入（v2.5-pro 不支持）

PROMPT = """请仔细阅读这篇论文（Zhao et al., Science 2024, "Radical-mediated click-clip reactions"）的全部 6 页（正文与图表），然后完成以下任务：

# 任务：提取论文中的所有"发现故事"（discovery stories）

每个发现故事 = 一个可以被编码为沙箱世界、让 AI Agent 通过试错去"重新发现"的完整研究过程。请对论文中的每一段核心发现，输出以下结构：

## 故事 N：<标题>

### 1. 研究问题
这个发现要回答什么问题？实验者最初知道什么、不知道什么？

### 2. 关键实验与步骤
按时间顺序列出核心实验步骤，每一步的输入（变量、试剂、条件）和输出（观察、表征结果）。

### 3. 搜索空间
Agent 需要探索的变量维度有哪些？每个维度的候选值是什么？总组合数大概多少？

### 4. 关键洞察（"原来如此"时刻）
实验者通过什么线索（颜色变化？产率数据？表征峰？）意识到正确答案的？这个洞察是否可以从已有化学知识推导，还是需要实验证据才能获得？

### 5. 可编码的规则（沙箱地面真相）
如果要把这个发现编码成沙箱，需要哪些隐藏规则？哪些信息对 Agent 可见、哪些不可见？

### 6. 人类路径
论文作者实际走过的路径（哪一步先做、哪一步后做、哪一步是偶然发现）。

请特别注意以下内容：
- 氧化剂筛选（NBS vs Selectfluor，什么条件用哪个，为什么）
- 机理验证（PTZ•+ 一价阳离子 → PTZ²⁺ 二价阳离子歧化，水的竞争副反应，CP[6] 超分子探测器）
- 氨基糖修饰（3-NH₂-α-CD，胺 vs 羟基选择性）
- 界面聚合（CCl₄-二甘醇两相体系，溶剂筛选过程）
- 光致剪断（380 nm 光还原，卤素抗衡离子 + 水的作用）
- 点击/剪断正交性（没有化学平衡，两条路径独立可调）

请用中文回答，尽量具体详细，包含化学细节（结构、条件、当量、波长、表征手段）。这是用于构建 AI Agent 沙箱世界的规格说明书，越详细越好。"""


def pdf_to_pages():
    """PDF → 每页 JPEG（压缩，控制请求体大小）"""
    workdir = "/tmp/paper_pages"
    os.makedirs(workdir, exist_ok=True)
    for f in glob.glob(os.path.join(workdir, "page-*.png")):
        os.remove(f)
    subprocess.run(["pdftoppm", "-png", "-r", "150", PDF_PATH,
                    os.path.join(workdir, "page")], check=True)

    pages = []
    for png in sorted(glob.glob(os.path.join(workdir, "page-*.png"))):
        img = Image.open(png).convert("RGB")
        jpg = png.replace(".png", ".jpg")
        img.save(jpg, "JPEG", quality=82)
        with open(jpg, "rb") as f:
            pages.append(base64.b64encode(f.read()).decode("utf-8"))
        print(f"  {os.path.basename(jpg)}: {os.path.getsize(jpg) / 1024:.0f} KB")
    return pages


def main():
    print("转换 PDF → 页面图片...")
    pages = pdf_to_pages()
    total_kb = sum(len(p) for p in pages) * 3 / 4 / 1024
    print(f"总大小: {total_kb:.0f} KB, {len(pages)} 页")

    content = [{"type": "text", "text": PROMPT}]
    for b64 in pages:
        content.append({"type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{b64}"}})

    payload = {
        "model": MODEL,
        "max_tokens": 8000,
        "temperature": 0.3,
        "messages": [{"role": "user", "content": content}],
    }

    req = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"api-key": API_KEY, "content-type": "application/json"},
    )
    print("发送请求到 MIMO V2.5（最长等 10 分钟）...")
    with urllib.request.urlopen(req, timeout=600) as resp:
        result = json.loads(resp.read().decode("utf-8"))

    msg = result["choices"][0]["message"]
    content_txt = msg.get("content") or ""
    reasoning = msg.get("reasoning_content") or ""
    usage = result.get("usage", {})

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write("# MiMo V2.5 论文分析：发现故事提取\n\n")
        f.write(f"> 模型: {result.get('model')} | prompt {usage.get('prompt_tokens')} tokens | "
                f"completion {usage.get('completion_tokens')} tokens\n\n---\n\n")
        f.write(content_txt)
        if reasoning:
            f.write("\n\n---\n\n## 附：MIMO 思维链\n\n")
            f.write(reasoning)

    print(f"分析完成 → {OUT_PATH}")
    print(f"usage: prompt={usage.get('prompt_tokens')} completion={usage.get('completion_tokens')}")
    print("\n" + "=" * 60 + "\n正文预览（前 2500 字）:\n" + "=" * 60)
    print(content_txt[:2500])


if __name__ == "__main__":
    main()
