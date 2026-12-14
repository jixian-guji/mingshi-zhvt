# -*- coding: utf-8 -*-
"""出预览图：从明史七册成品中取代表性页面，渲染 PNG。"""
import os, re, subprocess, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "预览")
os.makedirs(OUT, exist_ok=True)
HAN = re.compile(r"[\u4e00-\u9fff]")


def run(cmd):
    r = subprocess.run(cmd, capture_output=True)
    return r.stdout.decode("utf-8", "replace")


def pages(pdf):
    m = re.search(r"Pages:\s+(\d+)", run(["pdfinfo", pdf]))
    return int(m.group(1)) if m else 0


def text(pdf, p):
    return "".join(run(["pdftotext", "-f", str(p), "-l", str(p), pdf, "-"]).split())


def render(pdf, p, name, dpi=150):
    base = os.path.join(OUT, name)
    subprocess.run(["pdftoppm", "-f", str(p), "-l", str(p), "-r", str(dpi),
                    "-png", "-singlefile", pdf, base], capture_output=True)
    return base + ".png"


JOBS = [
    ("明史册1.pdf", "册一·本紀"),
    ("明史册2.pdf", "册二·志"),
    ("明史册3.pdf", "册三·志"),
    ("明史册4.pdf", "册四·志表"),
    ("明史册5.pdf", "册五·列傳"),
    ("明史册6.pdf", "册六·列傳"),
    ("明史册7.pdf", "册七·列傳"),
]

made = []
for pdf, label in JOBS:
    path = os.path.join(HERE, pdf)
    if not os.path.exists(path):
        print("缺 %s" % pdf)
        continue
    n = pages(path)
    tag = os.path.splitext(pdf)[0]
    # 封面
    made.append((label + " 封面", render(path, 1, tag + "_01封面")))
    # 正文：取字数最密的一页（跳过前20页）
    best, bn = None, 0
    for p in range(20, min(n, 80) + 1):
        c = len(HAN.findall(text(path, p)))
        if c > bn:
            best, bn = p, c
    if best:
        made.append((label + " 正文 p%d" % best, render(path, best, tag + "_02正文")))

# 总目（目录）两张
cat = os.path.join(HERE, "目录_明史.pdf")
if os.path.exists(cat):
    cn = pages(cat)
    for i in range(1, min(cn, 2) + 1):
        made.append(("总目 p%d" % i, render(cat, i, "目录_明史_p%d" % i)))

for label, p in made:
    print("%-20s %s" % (label, p))
print("共 %d 张，输出于 %s" % (len(made), OUT))
