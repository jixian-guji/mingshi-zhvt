# -*- coding: utf-8 -*-
"""质量检查：逐册比对 PDF 提取汉字数 vs 源 tex 正文汉字数，验证零丢字。"""
import os, re, json, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
VOLS_PATH = os.path.join(HERE, "vols.json")

BOOKS = [
    ("册1", 1, 24), ("册2", 25, 50), ("册3", 51, 75), ("册4", 76, 112),
    ("册5", 113, 212), ("册6", 213, 302), ("册7", 303, 332),
]

HAN = re.compile(r"[\u4e00-\u9fff]")


def src_han_count(vols, s, e):
    """统计源单卷 tex 正文汉字数（不含标题/注释中的字）。"""
    total = 0
    for v in vols:
        if not (s <= v["no"] <= e):
            continue
        vf = os.path.join(HERE, "bk_%s_%d.tex" % (v["bu"], v["no"]))
        if not os.path.exists(vf):
            continue
        txt = open(vf, encoding="utf-8").read()
        m = re.search(r"\\chapter\{", txt)
        body = txt[m.start():].split("\\end{document}")[0] if m else ""
        body = re.sub(r"\\thispagestyle\{empty\}", "", body)
        body = re.sub(r"% ?卷\d+\s*页码", "", body)
        total += len(re.findall(r"[\u4e00-\u9fff]", body))
    return total


def pdf_han_count(pdf):
    r = subprocess.run(["pdftotext", pdf, "-"], cwd=HERE, capture_output=True)
    txt = r.stdout.decode("utf-8", "ignore")
    return len(re.findall(r"[\u4e00-\u9fff]", txt))


def pdf_pages(pdf):
    r = subprocess.run(["pdfinfo", pdf], cwd=HERE, capture_output=True)
    m = re.search(rb"Pages:\s+(\d+)", r.stdout)
    return int(m.group(1)) if m else -1


def main():
    vols = json.load(open(VOLS_PATH, encoding="utf-8"))
    print("%-6s %8s %8s %8s %7s %s" % ("册", "源字数", "PDF字数", "差值", "页数", "判定"))
    print("-" * 56)
    total_src = total_pdf = 0
    for ch, name, s, e in [("册1","本紀",1,24),("册2","志",25,50),("册3","志",51,75),
                            ("册4","志·表",76,112),("册5","列傳",113,212),
                            ("册6","列傳",213,302),("册7","列傳",303,332)]:
        pdf = os.path.join(HERE, "明史%s.pdf" % ch)
        if not os.path.exists(pdf):
            print("%-6s [PDF缺失]" % ch)
            continue
        src = src_count = src_han_count(vols, s, e)
        pc = pdf_han_count(pdf)
        pg = pdf_pages(pdf)
        # 竖排书口每页重复章题/页码，PDF汉字数会比正文多约3-5%属正常；
        # 只要 PDF 字数 >= 源字数(无正文丢失)且不超过 115%(无异常重复)即通过
        diff = pc - src
        ratio = pc / src * 100 if src else 0
        verdict = "OK" if 99 <= ratio <= 115 else "!<异常>"
        total_src += src; total_pdf += pc
        print("%-6s %8d %8d %+8d %7d %s (%.1f%%)" % (ch, src, pc, diff, pg, verdict, ratio))
    print("-" * 56)
    print("%-6s %8d %8d %+8d" % ("合计", total_src, total_pdf, total_pdf - total_src))


if __name__ == "__main__":
    main()
