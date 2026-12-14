# -*- coding: utf-8 -*-
r"""重构合订本：各卷正文内联进单一 document 环境，避免 \input 完整文档导致嵌套。

关键修复：
1. 清理维基残留：__FORCETOC__ 魔术字、行首 # 列表标记
2. 大册自动拆分编译（规避 TeX pool size 溢出），再用 pdfunite 合并
3. 逐册验证 PDF 页数与提取字数
"""
import os, re, json, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
VOLS_PATH = os.path.join(HERE, "vols.json")
TITLE = "明史"

BOOK_LIST = [
    {"ch": "册1", "name": "本紀",  "s": 1,   "e": 24,  "split": 0},
    {"ch": "册2", "name": "志",    "s": 25,  "e": 50,  "split": 0},
    {"ch": "册3", "name": "志",    "s": 51,  "e": 75,  "split": 0},
    {"ch": "册4", "name": "志·表", "s": 76,  "e": 112, "split": 0},
    {"ch": "册5", "name": "列傳",  "s": 113, "e": 212, "split": 3},
    {"ch": "册6", "name": "列傳",  "s": 213, "e": 302, "split": 3},
    {"ch": "册7", "name": "列傳",  "s": 303, "e": 332, "split": 0},
]

HEADER = r"""\documentclass{zhvt-classic}

\usepackage{xcolor}
\usepackage{tikz}
\definecolor{sealbrown}{HTML}{874434}
\ExplSyntaxOn
\color_set:nnn { sealbrown } { HTML } { 874434 }
\ExplSyntaxOff

\zhvtset{
  grid color       = sealbrown,
  main font        = GenRyuMin2TW-SB,
  main font path   = C:/Users/Administrator/texmf/fonts/opentype/public/GenRyuMin2TW/,
  jiazhu font      = GenRyuMin2TW-M,
  jiazhu font path = C:/Users/Administrator/texmf/fonts/opentype/public/GenRyuMin2TW/,
  shukou page number chars = 5,
  shukou title chars = 4,
}

\title{明史}[%s][2.2]\author{明·張廷玉等　撰}
\maker{闲叟漫記·重製}

\ExplSyntaxOn
\AtBeginDocument{
  \dim_set:Nn \l__zhvt_shukou_chapter_title_start_dim
    { \l__zhvt_shukou_title_height_dim + \l__zhvt_font_size_dim * 2 }
  \dim_set:Nn \l__zhvt_shukou_page_number_start_dim
    { \l__zhvt_shukou_chapter_title_start_dim + \l__zhvt_shukou_chapter_title_height_dim }
}
\ExplSyntaxOff

\begin{document}
\xeCJKDeclareCharClass{CJK}{"25A1}
\xeCJKDeclareCharClass{CJK}{"25A0}
\xeCJKDeclareCharClass{CJK}{"25B2}
\xeCJKDeclareCharClass{CJK}{"25B3}
\xeCJKDeclareCharClass{CJK}{"25CB}
\xeCJKDeclareCharClass{CJK}{"25CE}
\xeCJKDeclareCharClass{CJK}{"2500}
\xeCJKDeclareCharClass{CJK}{"2506}
\xeCJKDeclareCharClass{CJK}{"3013}
\xeCJKDeclareCharClass{CJK}{"3016,"3017}
\xeCJKDeclareCharClass{CJK}{"3005}
"""

FOOTER = "\n\\end{document}\n"


def clean_body(body):
    r"""清理正文中的维基残留与 TeX 危险字符。"""
    # 维基强制目录魔术字（整行）
    body = re.sub(r"(?m)^\s*__FORCETOC__\s*$", "", body)
    body = body.replace("__FORCETOC__", "")
    # 行首 # 列表标记 → 删除（保留其后文字）
    body = re.sub(r"(?m)^#", "", body)
    # 去掉卷末 \thispagestyle 与 "% 卷N 页码" 注释行
    body = re.sub(r"\\thispagestyle\{empty\}", "", body)
    body = re.sub(r"(?m)^\s*% ?卷\d+\s*页码\s*$", "", body)
    return body


def extract_body(vol_file):
    r"""从单卷完整文档中提取 \chapter...到 \end{document} 前的正文（已清理）。"""
    txt = open(vol_file, encoding="utf-8").read()
    m = re.search(r"\\chapter\{", txt)
    if not m:
        return "", 0
    body = txt[m.start():].split("\\end{document}")[0].rstrip()
    body = clean_body(body)
    return body.strip(), len(body)


def gen_book_tex(out_path, name, vols, sel):
    """生成指定卷列表的内联合订本 tex。"""
    parts = [HEADER % name]
    total = 0
    for v in sel:
        vf = os.path.join(HERE, "bk_%s_%d.tex" % (v["bu"], v["no"]))
        if not os.path.exists(vf):
            print("  [WARN] missing %s" % vf)
            continue
        body, n = extract_body(vf)
        parts.append(body)
        total += n
    open(out_path, "w", encoding="utf-8").write("\n\n".join(parts) + FOOTER)
    return total


def run_xelatex(tex_name, passes=2):
    err_total = 0
    for i in range(passes):
        r = subprocess.run(["xelatex", "-interaction=nonstopmode", tex_name],
                           cwd=HERE, capture_output=True, timeout=900)
        out = r.stdout.decode("utf-8", "ignore") + r.stderr.decode("utf-8", "ignore")
        errs = re.findall(r"^! (.+)$", out, re.M)
        err_total = len(errs)
        print("    pass%d exit=%d errors=%d" % (i + 1, r.returncode, errs and err_total or 0))
        if errs:
            for e in errs[:3]:
                print("      ! " + e[:120])
    pdf = os.path.join(HERE, tex_name[:-4] + ".pdf")
    return pdf, err_total


def check_pdf(pdf):
    r = subprocess.run(["pdfinfo", pdf], cwd=HERE, capture_output=True)
    m = re.search(rb"Pages:\s+(\d+)", r.stdout)
    pages = int(m.group(1)) if m else -1
    r = subprocess.run(["pdftotext", pdf, "-"], cwd=HERE, capture_output=True)
    txt = r.stdout.decode("utf-8", "ignore")
    chars = len(re.findall(r"[\u4e00-\u9fff]", txt))
    return pages, chars


def build_book(book, vols):
    ch, name = book["ch"], book["name"]
    sel = sorted([v for v in vols if book["s"] <= v["no"] <= book["e"]], key=lambda v: v["no"])
    print("Building %s (%s) vols %d-%d, %d vols, split=%d" %
          (ch, name, book["s"], book["e"], len(sel), book["split"]))

    n = book["split"]
    if n == 0:
        tex = os.path.join(HERE, "明史%s.tex" % ch)
        total = gen_book_tex(tex, name, vols, sel)
        print("  %s : %d body chars" % (os.path.basename(tex), total))
        pdf, errs = run_xelatex(os.path.basename(tex))
        pg, ch_ct = check_pdf(pdf)
        print("  RESULT %s : %d pages, %d chars, %d errors" % (os.path.basename(pdf), pg, ch_ct, errs))
        return
    # 拆分编译
    chunks = [sel[i * len(sel) // n:(i + 1) * len(sel) // n] for i in range(n)]
    sub_pdfs = []
    for idx, chunk in enumerate(chunks, 1):
        part = "%s_p%d" % (ch, idx)
        tex = os.path.join(HERE, "明史%s.tex" % part)
        total = gen_book_tex(tex, name, vols, chunk)
        print("  %s : %d vols %d-%d, %d chars" %
              (os.path.basename(tex), len(chunk), chunk[0]["no"], chunk[-1]["no"], total))
        pdf, errs = run_xelatex(os.path.basename(tex))
        pg, ch_ct = check_pdf(pdf)
        print("    -> %d pages, %d chars, %d errors" % (pg, ch_ct, errs))
        sub_pdfs.append(os.path.basename(pdf))
    # 合并
    merged = "明史%s.pdf" % ch
    r = subprocess.run(["pdfunite"] + sub_pdfs + [merged], cwd=HERE, capture_output=True)
    if r.returncode == 0:
        pg, ch_ct = check_pdf(os.path.join(HERE, merged))
        print("  MERGED %s : %d pages, %d chars" % (merged, pg, ch_ct))
    else:
        print("  [ERR] pdfunite failed: %s" % r.stderr.decode("utf-8", "ignore")[:200])


def main():
    vols = json.load(open(VOLS_PATH, encoding="utf-8"))
    target = sys.argv[1:] or [b["ch"] for b in BOOK_LIST]
    for book in BOOK_LIST:
        if book["ch"] in target:
            build_book(book, vols)


if __name__ == "__main__":
    main()
