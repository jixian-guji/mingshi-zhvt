# -*- coding: utf-8 -*-
"""《明史》tex 生成器 → 逐卷 bk_{category}_{num}.tex + 合订本

策略：
- 每个卷生成独立 bk_{category}_{num}.tex 文件（编译预览用）
- 合订本按册分组，生成册合订本 .tex 文件
- 册划分：纪24 + 志21/25/19 + 表13 + 列传按100卷一块
- 大册(>100卷)用 half 拆分编译

部类代号：benji 纪、zhi 志、biao 表、lie 列传、other 其他
"""
import json, os, re, subprocess, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
VOLS_PATH = os.path.join(HERE, "vols.json")
OUT_DIR = HERE
TITLE = "明史"
AUTHOR = "明·張廷玉等　撰"
MAKE = "闲叟漫記·重製"
SEAL_PNG = os.path.join(HERE, "yshs.png")

# 部类中文映射
BU_CN = {
    "benji": "本紀", "zhi": "志", "biao": "表", "lie": "列傳", "other": "總",
}
# 合订本册名称（中文）
CHAPTER_NAMES = {
    "册1": "本紀",
    "册2": "志",
    "册3": "志",
    "册4": "志·表",
    "册5": "列傳",
    "册6": "列傳",
    "册7": "列傳",
}

# 册划分定义：每个册由卷号范围指定
BOOK_LIST = [
    {"no_start": 1, "no_end": 24, "ch": "册1", "name": "本紀"},
    {"no_start": 25, "no_end": 50, "ch": "册2", "name": "志"},
    {"no_start": 51, "no_end": 75, "ch": "册3", "name": "志"},
    {"no_start": 76, "no_end": 112, "ch": "册4", "name": "志·表"},
    {"no_start": 113, "no_end": 212, "ch": "册5", "name": "列傳"},
    {"no_start": 213, "no_end": 302, "ch": "册6", "name": "列傳"},
    {"no_start": 303, "no_end": 332, "ch": "册7", "name": "列傳"},
]

# half拆分策略：超过100卷的大册拆分
HALF_THRESHOLD = 100


def build_class_header(book_title, bu_cn, cover_mul=2.2):
    """生成document class+packages部分。"""
    title_line = "\\title{%s}[%s][%s]" % (book_title, bu_cn, cover_mul)
    header = r"""\documentclass{zhvt-classic}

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

% 封面标题倍数：2.2 倍
%s
\author{明·張廷玉等　撰}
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
\xeCJKDeclareCharClass{CJK}{"25CB}
\xeCJKDeclareCharClass{CJK}{"25CE}
\xeCJKDeclareCharClass{CJK}{"2500}
\xeCJKDeclareCharClass{CJK}{"2506}
\xeCJKDeclareCharClass{CJK}{"3013}
\xeCJKDeclareCharClass{CJK}{"3016,"3017}
\xeCJKDeclareCharClass{CJK}{"3005}

% 阙文方框 / 小节圈 / 志书小节横线 归 CJK 字类
%

"""
    return header.replace("%s\n", title_line)


def build_class_footer():
    """生成document class+packages+body后的收尾。"""
    return r"""
\end{document}
"""


def gen_per_vol_tex(vol_data):
    """为单卷生成 bk_{bu}_{no}.tex。"""
    bu = vol_data["bu"]
    no = vol_data["no"]
    title = vol_data.get("title", "")
    paras = vol_data.get("paras", [])
    bu_cn = BU_CN.get(bu, "other")

    lines = []
    lines.append(build_class_header("明史", bu_cn, 2.2))

    # 卷名标题
    title = title[:20] + ("…" if len(title) > 20 else "")
    lines.append("\\chapter{明史·" + bu_cn + title + "}")

    # 正文
    for p in paras:
        # 跳过空段
        if not p.strip():
            continue
        # 移除可能的卷号前缀
        p = re.sub(r"^明史[·•]\s*卷?\d*\s*", "", p)
        p = re.sub(r"^第[〇零一二三四五六七八九十百千0-9]+\s*", "", p)
        lines.append(p)

    # 页码
    lines.append("\\thispagestyle{empty}")
    lines.append(f"% 卷{no} 页码")
    lines.append("")

    lines.append(build_class_footer())

    tex = "\n".join(lines)
    out_name = f"bk_{bu}_{no}.tex"
    out_path = os.path.join(OUT_DIR, out_name)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(tex)
    return out_name


def gen_volume_catalog_entry(vol_data):
    """目录条目：一条 = 卷名 + 页码锚点。"""
    bu = vol_data["bu"]
    no = vol_data["no"]
    title = vol_data.get("title", "")
    bu_cn = BU_CN.get(bu, "other")
    juan_str = f"卷{no}" if no <= 99 else (
        f"卷{cn_short(no)}" if no < 100 else f"卷{cn_full(no)}"
    )
    return f"\\par\\hspace{{4em}}{juan_str}\\hspace{{4em}}{title or ''}"


def cn_short(n):
    """10以内简写。"""
    if n < 10:
        return "〇一二三四五六七八九"[n] if n != 0 else "零"
    return str(n)


def cn_full(n):
    """完整中文数字(千位以上)。"""
    if n < 10000:
        return cn_short(n)
    s = str(n)
    units = ["", "十", "百", "千", "萬"]
    out = ""
    zero_pending = False
    for i, c in enumerate(reversed(s)):
        d = int(c)
        u = units[i // 4 if i >= 8 else (i % 4 if i % 4 < 4 else 0)]
        if i >= 8:  # 万
            u = ["", "十", "百", "千", "萬"][i // 4]
        if d == 0:
            if out and not out.endswith("〇"):
                zero_pending = True
            continue
        if zero_pending:
            out = "〇" + out
            zero_pending = False
        out = "〇一二三四五六七八九"[d] + u + out
    return out


def gen_catalog_tex():
    """生成目录_明史.tex。"""
    vols = json.load(open(VOLS_PATH, encoding="utf-8"))
    lines = []
    lines.append(build_class_header("明史", "其他", cover_mul=2.2))
    lines.append("% 目录")

    for vol in vols:
        entry = gen_volume_catalog_entry(vol)
        lines.append(entry)

    lines.append(build_class_footer())

    out_path = os.path.join(OUT_DIR, "目录_明史.tex")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return len(vols)


def gen_book_tex(book_no, name, no_start, no_end, max_vol=None):
    """生成合订本 tex 文件（input all volumes in range）。"""
    vols = json.load(open(VOLS_PATH, encoding="utf-8"))

    vols_in_range = [v for v in vols if no_start <= v["no"] <= no_end]
    if max_vol:
        vols_in_range = vols_in_range[:max_vol]

    lines = []
    lines.append(build_class_header(TITLE, name, cover_mul=2.2))
    # \title 已由 build_class_header 提供
    lines.append(f"\\author{{明·張廷玉等　撰}}")
    lines.append(f"\\maker{{闲叟漫記·重製}}")

    # 输入各卷
    for vol in vols_in_range:
        # 卷文件名：bk_{bu}_{no}.tex
        vol_file = f"bk_{vol['bu']}_{vol['no']}.tex"
        lines.append(f"\\input{{{vol_file}}}")

    lines.append(build_class_footer())

    out_name = f"明史{name}.tex"
    # 避免与目录同名冲突
    if out_name == "目录_明史.tex":
        out_name = "book_ming_{0}.tex".format(book_no)
    out_path = os.path.join(OUT_DIR, out_name)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return len(vols_in_range)


def half_split(tex_file, half_file):
    """拆分tex文件为两半，分别编译后用pdfunite合并。

    strategy: 按input顺序拆分，前半在左边，后半在右边
    简化版：直接用流式处理，后半用\input前引号保护
    实际上更简单：把整个文件按条目拆分成两个文件
    """
    vols = json.load(open(VOLS_PATH, encoding="utf-8"))
    # 找所有 \input 语句的位置
    inputs = re.findall(r"\\input\{([^}]+)\}", open(tex_file, encoding="utf-8").read())
    mid = len(inputs) // 2

    # 构建前半部分
    head_lines = []
    for i, ins in enumerate(inputs):
        if i < mid:
            head_lines.append(f"\\input{{{ins}}}")
    head_lines.append("\\end{document}")
    head_tex = "\n".join(head_lines)

    # 构建后半部分
    tail_lines = []
    for ins in inputs[mid:]:
        tail_lines.append(f"\\input{{{ins}}}")
    tail_lines.append("\\end{document}")
    tail_tex = "\n".join(tail_lines)

    head_path = os.path.join(OUT_DIR, half_file)
    tail_path = os.path.join(OUT_DIR, half_file.replace(".tex", "_b.tex"))

    with open(head_path, "w", encoding="utf-8") as f:
        f.write(head_tex)
    with open(tail_path, "w", encoding="utf-8") as f:
        f.write(tail_tex)

    return head_path, tail_path


def main():
    # 1. 生成逐卷tex
    vols = json.load(open(VOLS_PATH, encoding="utf-8"))
    moved = 0
    for vol in vols:
        fname = gen_per_vol_tex(vol)
        moved += 1

    print(f"生成逐卷tex: {moved} 个文件")

    # 2. 生成目录
    n_entries = gen_catalog_tex()
    print(f"生成目录: {n_entries} 条")

    # 3. 生成合订本（按册分组）
    book_count = 0
    for book in BOOK_LIST:
        n_vols = gen_book_tex(
            book_count + 1,
            book["ch"],
            book["no_start"],
            book["no_end"],
        )
        book_count += 1
        print(f"  合订本{book['ch']}: {n_vols} 卷 → 明史{book['ch']}.tex")

    # 4. half拆分大册
    big_books = [b for b in BOOK_LIST if (b["no_end"] - b["no_start"]) > HALF_THRESHOLD]
    if big_books:
        print(f"\n需half拆分: {len(big_books)} 个大册")
        for b in big_books:
            tex_file = f"明史{b['ch']}.tex"
            half_file = f"明史{b['ch']}_half.tex"
            hp, tp = half_split(tex_file, half_file)
            print(f"  拆分 {b['ch']}: {hp} + {tp}")

    print(f"\n完成！合订本共 {book_count} 个")


if __name__ == "__main__":
    main()