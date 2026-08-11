"""定向阅读论文 SI 指定页（MIMO V2.5 多模态）——世界定义用。

用法: python read_si_pages.py --pages 87-98 --prompt "..." --out results/_si_notes.md
"""
import argparse
import base64
import glob
import json
import os
import subprocess
import urllib.request
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF_PATH = os.path.join(ROOT, "Zhao et al. - 2024 - Radical-mediated click-clip reactions.pdf")
API_URL = "https://api.xiaomimimo.com/v1/chat/completions"
API_KEY = os.environ.get("MIMO_API_KEY")  # 从环境变量/.env 读取，勿硬编码
MODEL = os.environ.get("MIMO_MODEL", "mimo-v2.5")


def pages_to_jpegs(start, end):
    workdir = "/tmp/si_pages"
    os.makedirs(workdir, exist_ok=True)
    for f in glob.glob(os.path.join(workdir, "p-*.png")):
        os.remove(f)
    subprocess.run(["pdftoppm", "-png", "-r", "130",
                    "-f", str(start), "-l", str(end), PDF_PATH,
                    os.path.join(workdir, "p")], check=True)
    out = []
    for png in sorted(glob.glob(os.path.join(workdir, "p-*.png"))):
        img = Image.open(png).convert("RGB")
        jpg = png.replace(".png", ".jpg")
        img.save(jpg, "JPEG", quality=75)
        with open(jpg, "rb") as f:
            out.append(base64.b64encode(f.read()).decode("utf-8"))
        print(f"  {os.path.basename(jpg)}: {os.path.getsize(jpg)/1024:.0f} KB")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", required=True, help="如 87-98")
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    start, end = (int(x) for x in args.pages.split("-"))

    print(f"转换 PDF 页 {start}-{end} ...")
    pages = pages_to_jpegs(start, end)

    content = [{"type": "text", "text": args.prompt}]
    for b64 in pages:
        content.append({"type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{b64}"}})
    payload = {
        "model": MODEL, "max_tokens": 6000, "temperature": 0.2,
        "messages": [{"role": "user", "content": content}],
    }
    req = urllib.request.Request(
        API_URL, data=json.dumps(payload).encode("utf-8"),
        headers={"api-key": API_KEY, "content-type": "application/json"})
    print("发送请求（最长等 10 分钟）...")
    with urllib.request.urlopen(req, timeout=600) as resp:
        result = json.loads(resp.read().decode("utf-8"))
    msg = result["choices"][0]["message"]
    text = msg.get("content") or ""
    reasoning = msg.get("reasoning_content") or ""
    usage = result.get("usage", {})

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(f"# SI 定向阅读（PDF 页 {args.pages}）\n\n")
        f.write(f"> 模型: {result.get('model')} | completion {usage.get('completion_tokens')} tokens\n\n---\n\n")
        f.write(text)
        if reasoning:
            f.write("\n\n---\n\n## MIMO 思维链\n\n" + reasoning)
    print(f"完成 → {args.out}")


if __name__ == "__main__":
    main()
