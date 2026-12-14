# -*- coding: utf-8 -*-
"""《明史》维基文库底本解析器 → vols.json

底本：维基文库《明史/卷1-332》繁体 wikitext。
明史结构：本纪24卷、志62卷、表13卷、列传220卷（共319卷+附录）。
"""
import json, os, re, opencc

HERE = os.path.dirname(os.path.abspath(__file__))
WIKI_DIR = os.path.join(HERE, "wiki")
CC = opencc.OpenCC("t2s")
TOTAL = 332

SECTION_MAP = {
    "本紀": "benji", "本纪": "benji",
    "志": "zhi",
    "表": "biao",
    "列傳": "lie", "列传": "lie",
    "列傳一": "lie", "列傳二": "lie",
    "列傳三": "lie", "列傳四": "lie",
    "列傳五": "lie", "列傳六": "lie",
    "列傳七": "lie", "列傳八": "lie",
    "列傳九": "lie", "列傳十": "lie",
    "列傳十一": "lie", "列傳十二": "lie",
    "列傳十三": "lie", "列傳十四": "lie",
    "列傳十五": "lie", "列傳十六": "lie",
    "列傳十七": "lie", "列傳十八": "lie",
    "列傳十九": "lie", "列傳二十": "lie",
    "列傳二十一": "lie", "列傳二十二": "lie",
    "列傳二十三": "lie", "列傳二十四": "lie",
    "列傳二十五": "lie", "列傳二十六": "lie",
    "列傳二十七": "lie", "列傳二十八": "lie",
    "列傳二十九": "lie", "列傳三十": "lie",
    "列傳三十一": "lie", "列傳三十二": "lie",
    "列傳三十三": "lie", "列傳三十四": "lie",
    "列傳三十五": "lie", "列傳三十六": "lie",
    "列傳三十七": "lie", "列傳三十八": "lie",
    "列傳三十九": "lie", "列傳四十": "lie",
    "列傳四十一": "lie", "列傳四十二": "lie",
    "列傳四十三": "lie", "列傳四十四": "lie",
    "列傳四十五": "lie", "列傳四十六": "lie",
    "列傳四十七": "lie", "列傳四十八": "lie",
    "列傳四十九": "lie", "列傳五十": "lie",
    "列傳五十一": "lie", "列傳五十二": "lie",
    "列傳五十三": "lie", "列傳五十四": "lie",
    "列傳五十五": "lie", "列傳五十六": "lie",
    "列傳五十七": "lie", "列傳五十八": "lie",
    "列傳五十九": "lie", "列傳六十": "lie",
    "列傳六十一": "lie", "列傳六十二": "lie",
    "列傳六十三": "lie", "列傳六十四": "lie",
    "列傳六十五": "lie", "列傳六十六": "lie",
    "列傳六十七": "lie", "列傳六十八": "lie",
    "列傳六十九": "lie", "列傳七十": "lie",
    "列傳七十一": "lie", "列傳七十二": "lie",
    "列傳七十三": "lie", "列傳七十四": "lie",
    "列傳七十五": "lie", "列傳七十六": "lie",
    "列傳七十七": "lie", "列傳七十八": "lie",
    "列傳七十九": "lie", "列傳八十": "lie",
    "列傳八十一": "lie", "列傳八十二": "lie",
    "列傳八十三": "lie", "列傳八十四": "lie",
    "列傳八十五": "lie", "列傳八十六": "lie",
    "列傳八十七": "lie", "列傳八十八": "lie",
    "列傳八十九": "lie", "列傳九十": "lie",
    "列傳九十一": "lie", "列傳九十二": "lie",
    "列傳九十三": "lie", "列傳九十四": "lie",
    "列傳九十五": "lie", "列傳九十六": "lie",
    "列傳九十七": "lie", "列傳九十八": "lie",
    "列傳九十九": "lie", "列傳一百": "lie",
    "列傳一百零一": "lie", "列傳一百零二": "lie",
    "列傳一百零三": "lie", "列傳一百零四": "lie",
    "列傳一百零五": "lie", "列傳一百零六": "lie",
    "列傳一百零七": "lie", "列傳一百零八": "lie",
    "列傳一百零九": "lie", "列傳一百一十": "lie",
    "列傳一百一十一": "lie", "列傳一百一十二": "lie",
    "列傳一百一十三": "lie", "列傳一百一十四": "lie",
    "列傳一百一十五": "lie", "列傳一百一十六": "lie",
    "列傳一百一十七": "lie", "列傳一百一十八": "lie",
    "列傳一百一十九": "lie", "列傳一百二十": "lie",
    "列傳一百二十一": "lie", "列傳一百二十二": "lie",
    "列傳一百二十三": "lie", "列傳一百二十四": "lie",
    "列傳一百二十五": "lie", "列傳一百二十六": "lie",
    "列傳一百二十七": "lie", "列傳一百二十八": "lie",
    "列傳一百二十九": "lie", "列傳一百三十": "lie",
    "列傳一百三十一": "lie", "列傳一百三十二": "lie",
    "列傳一百三十三": "lie", "列傳一百三十四": "lie",
    "列傳一百三十五": "lie", "列傳一百三十六": "lie",
    "列傳一百三十七": "lie", "列傳一百三十八": "lie",
    "列傳一百三十九": "lie", "列傳一百四十": "lie",
    "列傳一百四十一": "lie", "列傳一百四十二": "lie",
    "列傳一百四十三": "lie", "列傳一百四十四": "lie",
    "列傳一百四十五": "lie", "列傳一百四十六": "lie",
    "列傳一百四十七": "lie", "列傳一百四十八": "lie",
    "列傳一百四十九": "lie", "列傳一百五十": "lie",
    "列傳一百五十一": "lie", "列傳一百五十二": "lie",
    "列傳一百五十三": "lie", "列傳一百五十四": "lie",
    "列傳一百五十五": "lie", "列傳一百五十六": "lie",
    "列傳一百五十七": "lie", "列傳一百五十八": "lie",
    "列傳一百五十九": "lie", "列傳一百六十": "lie",
    "列傳一百六十一": "lie", "列傳一百六十二": "lie",
    "列傳一百六十三": "lie", "列傳一百六十四": "lie",
    "列傳一百六十五": "lie", "列傳一百六十六": "lie",
    "列傳一百六十七": "lie", "列傳一百六十八": "lie",
    "列傳一百六十九": "lie", "列傳一百七十": "lie",
    "列傳一百七十一": "lie", "列傳一百七十二": "lie",
    "列傳一百七十三": "lie", "列傳一百七十四": "lie",
    "列傳一百七十五": "lie", "列傳一百七十六": "lie",
    "列傳一百七十七": "lie", "列傳一百七十八": "lie",
    "列傳一百七十九": "lie", "列傳一百八十": "lie",
    "列傳一百八十一": "lie", "列傳一百八十二": "lie",
    "列傳一百八十三": "lie", "列傳一百八十四": "lie",
    "列傳一百八十五": "lie", "列傳一百八十六": "lie",
    "列傳一百八十七": "lie", "列傳一百八十八": "lie",
    "列傳一百八十九": "lie", "列傳一百九十": "lie",
    "列傳一百九十一": "lie", "列傳一百九十二": "lie",
    "列傳一百九十三": "lie", "列傳一百九十四": "lie",
    "列傳一百九十五": "lie", "列傳一百九十六": "lie",
    "列傳一百九十七": "lie", "列傳一百九十八": "lie",
    "列傳一百九十九": "lie", "列傳二百": "lie",
    "列傳二百零一": "lie", "列傳二百零二": "lie",
    "列傳二百零三": "lie", "列傳二百零四": "lie",
    "列傳二百零五": "lie", "列傳二百零六": "lie",
    "列傳二百零七": "lie", "列傳二百零八": "lie",
    "列傳二百零九": "lie", "列傳二百一十": "lie",
    "列傳二百一十一": "lie", "列傳二百一十二": "lie",
    "列傳二百一十三": "lie", "列傳二百一十四": "lie",
    "列傳二百一十五": "lie", "列傳二百一十六": "lie",
    "列傳二百一十七": "lie", "列傳二百一十八": "lie",
    "列傳二百一十九": "lie", "列傳二百二十": "lie",
    "列傳二百二十一": "lie", "列傳二百二十二": "lie",
    "列傳二百二十三": "lie", "列傳二百二十四": "lie",
    "列傳二百二十五": "lie", "列傳二百二十六": "lie",
    "列傳二百二十七": "lie", "列傳二百二十八": "lie",
    "列傳二百二十九": "lie", "列傳二百三十": "lie",
    "列傳二百三十一": "lie", "列傳二百三十二": "lie",
    "列傳二百三十三": "lie", "列傳二百三十四": "lie",
    "列傳二百三十五": "lie", "列傳二百三十六": "lie",
    "列傳二百三十七": "lie", "列傳二百三十八": "lie",
    "列傳二百三十九": "lie", "列傳二百四十": "lie",
    "列傳二百四十一": "lie", "列傳二百四十二": "lie",
    "列傳二百四十三": "lie", "列傳二百四十四": "lie",
    "列傳二百四十五": "lie", "列傳二百四十六": "lie",
    "列傳二百四十七": "lie", "列傳二百四十八": "lie",
    "列傳二百四十九": "lie", "列傳二百五十": "lie",
    "列傳二百五十一": "lie", "列傳二百五十二": "lie",
    "列傳二百五十三": "lie", "列傳二百五十四": "lie",
    "列傳二百五十五": "lie", "列傳二百五十六": "lie",
    "列傳二百五十七": "lie", "列傳二百五十八": "lie",
    "列傳二百五十九": "lie", "列傳二百六十": "lie",
    "列傳二百六十一": "lie", "列傳二百六十二": "lie",
    "列傳二百六十三": "lie", "列傳二百六十四": "lie",
    "列傳二百六十五": "lie", "列傳二百六十六": "lie",
    "列傳二百六十七": "lie", "列傳二百六十八": "lie",
    "列傳二百六十九": "lie", "列傳二百七十": "lie",
    "列傳二百七十一": "lie", "列傳二百七十二": "lie",
    "列傳二百七十三": "lie", "列傳二百七十四": "lie",
    "列傳二百七十五": "lie", "列傳二百七十六": "lie",
    "列傳二百七十七": "lie", "列傳二百七十八": "lie",
    "列傳二百七十九": "lie", "列傳二百八十": "lie",
    "列傳二百八十一": "lie", "列傳二百八十二": "lie",
    "列傳二百八十三": "lie", "列傳二百八十四": "lie",
    "列傳二百八十五": "lie", "列傳二百八十六": "lie",
    "列傳二百八十七": "lie", "列傳二百八十八": "lie",
    "列傳二百八十九": "lie", "列傳二百九十": "lie",
    "列傳二百九十一": "lie", "列傳二百九十二": "lie",
    "列傳二百九十三": "lie", "列傳二百九十四": "lie",
    "列傳二百九十五": "lie", "列傳二百九十六": "lie",
    "列傳二百九十七": "lie", "列傳二百九十八": "lie",
    "列傳二百九十九": "lie", "列傳三百": "lie",
    "列傳三百零一": "lie", "列傳三百零二": "lie",
    "列傳三百零三": "lie", "列傳三百零四": "lie",
    "列傳三百零五": "lie", "列傳三百零六": "lie",
    "列傳三百零七": "lie", "列傳三百零八": "lie",
    "列傳三百零九": "lie", "列傳三百一十": "lie",
    "列傳三百一十一": "lie", "列傳三百一十二": "lie",
    "列傳三百一十三": "lie", "列傳三百一十四": "lie",
    "列傳三百一十五": "lie", "列傳三百一十六": "lie",
    "列傳三百一十七": "lie", "列傳三百一十八": "lie",
    "列傳三百一十九": "lie", "列傳三百二十": "lie",
    "列傳三百二十一": "lie", "列傳三百二十二": "lie",
    "列傳三百二十三": "lie", "列傳三百二十四": "lie",
    "列傳三百二十五": "lie", "列傳三百二十六": "lie",
    "列傳三百二十七": "lie", "列傳三百二十八": "lie",
    "列傳三百二十九": "lie", "列傳三百三十": "lie",
    "列傳三百三十一": "lie", "列傳三百三十二": "lie",
}

def strip_templates_stack(s):
    """栈式剥离模板：保留 YL，删除其余全部。"""
    out = []
    i = 0
    n = len(s)
    while i < n:
        if s.startswith("{{", i):
            depth = 0
            j = i
            while j < n:
                if s.startswith("{{", j):
                    depth += 1
                    j += 2
                elif s.startswith("}}", j):
                    depth -= 1
                    j += 2
                    if depth == 0:
                        break
                else:
                    j += 1
            inner = s[i + 2:j - 2] if j <= n else s[i + 2:]
            head = inner.split("|", 1)[0].strip()
            if head == "YL":
                content = inner.split("|", 1)[1] if "|" in inner else ""
                out.append(strip_templates_stack(content))
            elif head == "PUA":
                out.append(inner.split("|", 1)[1] if "|" in inner else "")
            i = j
        else:
            out.append(s[i])
            i += 1
    return "".join(out)


def extract_section(raw):
    """从 header2 的 section 参数提取卷名（去格式标记、卷号前缀）。"""
    m = re.search(r"section\s*=\s*([^\n|{}]+)", raw)
    if not m:
        return ""
    sec = m.group(1)
    # 去掉所有 '''...''' 粗体标记
    sec = re.sub(r"'''(.+?)'''", r"\1", sec, flags=re.S)
    # 去 <br> 标签
    sec = re.sub(r"<br\s*/?>", "", sec)
    # 去其他 HTML 尖括号
    sec = re.sub(r"<[^>]+>", "", sec)
    # 统一 巻 → 卷
    sec = re.sub(r"\u200b+", "", sec)
    sec = sec.replace("巻", "卷")
    # 全角空格 → 普通空格
    sec = sec.replace("\u3000", " ")
    # 去掉卷号前缀: 卷一二/卷一百一十三/卷三百
    sec = re.sub(r"^卷[一二三四五六七八九十百千万零〇]+", "", sec).strip()
    sec = re.sub(r"\s+", " ", sec).strip()
    return sec


def parse_row_cells(body):
    """行内单元格解析。"""
    cells = []
    cur = []
    i = 0
    n = len(body)
    while i < n:
        if body.startswith("{{", i):
            depth = 0
            j = i
            while j < n:
                if body.startswith("{{", j):
                    depth += 1
                    j += 2
                elif body.startswith("}}", j):
                    depth -= 1
                    j += 2
                    if depth == 0:
                        break
                else:
                    j += 1
            cur.append(body[i:j])
            i = j
        elif body[i] == "|":
            cells.append("".join(cur))
            cur = []
            i += 1
        else:
            cur.append(body[i])
            i += 1
    cells.append("".join(cur))
    return cells


def flatten_table(tbl):
    """单张 wikitable → 段列表。"""
    paras = []
    cur_cells = []
    for ln in tbl.split("\n"):
        s = ln.strip()
        if s.startswith("|-"):
            if cur_cells:
                paras.append(" ".join(cur_cells))
                cur_cells = []
            continue
        if s.startswith("|+"):
            if cur_cells:
                paras.append(" ".join(cur_cells))
                cur_cells = []
            t = re.sub(r"^\|\+", "", s)
            t = strip_templates_stack(t)
            t = re.sub(r"<[^>]+>", "", t).replace("'''", "").replace("''", "")
            t = t.strip().strip(";:").strip()
            if t:
                paras.append(t)
            continue
        if s.startswith("|"):
            body = s[1:]
            for cell in parse_row_cells(body):
                c = cell.strip()
                if not c or c == "\u3000" or c.startswith("width=") or c.startswith("align="):
                    continue
                c = c.strip(";")
                if c:
                    cur_cells.append(c)
    if cur_cells:
        paras.append(" ".join(cur_cells))
    return paras


def split_tables(raw):
    """wikitable 区拍平为段，表格外文本原样返回。"""
    paras = []
    rest = []
    i = 0
    n = len(raw)
    while i < n:
        if raw.startswith("{|", i):
            j = raw.find("|}", i)
            j = n if j < 0 else j
            paras.extend(flatten_table(raw[i:j]))
            i = j + 2
        else:
            rest.append(raw[i])
            i += 1
    return paras, "".join(rest)


def clean_wiki(raw):
    """维基 wikitext → 干净简体段落列表。"""
    s = raw
    s = re.sub(r"\{\{YL\|([^}\n]+)\}(?!\})", r"{{YL|\1}}", s)
    tbl_paras, s = split_tables(s)
    s = strip_templates_stack(s)
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"\[\[([^\]|]*\|)?([^\]]*)\]\]", r"\2", s)
    s = s.replace("'''", "").replace("''", "")
    s = re.sub(r"^=+[^=]+=+\s*$", "", s, flags=re.M)
    s = s.replace("__TOC__", "")
    s = CC.convert(s)
    s = re.sub(r"\{([^{}]{2,4})\}", lambda m: m.group(1), s)
    s = re.sub(r"-\{([^{}]*)\}-", r"\1", s)
    paras = []
    for ln in s.split("\n"):
        t = ln.strip()
        if not t:
            continue
        if re.match(r"^(title|section|author|previous|next|notes|times|theme)\s*=", t):
            continue
        t = re.sub(r"）\}\}$", "", t)
        t = re.sub(r"\}\}$", "", t)
        t = t.replace("}}", "")
        paras.append(t)
    tbl_out = []
    for p in tbl_paras:
        p = strip_templates_stack(p)
        p = re.sub(r"<[^>]+>", "", p)
        p = re.sub(r"\[\[([^\]|]*\|)?([^\]]*)\]\]", r"\2", p)
        p = p.replace("'''", "").replace("''", "")
        p = CC.convert(p)
        p = re.sub(r"-\{([^{}]*)\}-", r"\1", p)
        p = p.replace("}}", "")
        p = p.strip()
        if p:
            tbl_out.append(p)
    return paras + tbl_out


def cn_num(n):
    """阿拉伯数字 → 中文数字。"""
    if n < 10:
        return "〇" if n == 0 else "零一二三四五六七八九"[n]
    s = str(n)
    units = ["", "十", "百", "千"]
    out = ""
    zero_pending = False
    for i, c in enumerate(reversed(s)):
        d = int(c)
        u = units[i]
        if d == 0:
            if out and not out.endswith("〇"):
                zero_pending = True
            continue
        if zero_pending:
            out = "〇" + out
            zero_pending = False
        out = "〇一二三四五六七八九"[d] + u + out
    return out


def extract_category(sec):
    """从 section 名提取部类代号。"""
    for key in SECTION_MAP:
        if sec.startswith(key):
            return SECTION_MAP[key]
    return "other"


def main():
    vols = []
    missing = []
    for v in range(1, TOTAL + 1):
        fp = os.path.join(WIKI_DIR, "%03d.txt" % v)
        if not os.path.exists(fp):
            missing.append(v)
            vols.append({"no": v, "juanstr": "卷" + cn_num(v), "bu": "other",
                         "title": "", "paras": [], "src": "missing"})
            continue
        raw = open(fp, encoding="utf-8").read()
        sec = extract_section(raw)
        bu = "other"
        if sec:
            bu = extract_category(sec)
            # Also extract title from section
            for key in SECTION_MAP:
                if sec.startswith(key):
                    rest = sec[len(key):].strip()
                    rest = re.sub(r"^第[〇零一二三四五六七八九十百千0-9]+", "", rest).strip()
                    title = rest
                    break
            else:
                title = sec
        else:
            title = ""
        paras = clean_wiki(raw)
        # Remove section headers (== {...} ==)
        paras = [p for p in paras if not re.match(r"^==", p)]
        # Remove prefix annotations like 明史·卷XX
        paras = [re.sub(r"^明史[·•]\s*卷?\d*\s*", "", p) for p in paras]
        paras = [re.sub(r"^[:;]+", "", p) for p in paras]
        vols.append({"no": v, "juanstr": "卷" + cn_num(v), "bu": bu,
                     "title": title, "paras": paras, "src": "wiki"})

    json.dump(vols, open(os.path.join(HERE, "vols.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    hanpat = re.compile(r"[\u4e00-\u9fff]")
    total = sum(len(hanpat.findall("".join(v["paras"]))) for v in vols)
    nos = [v["no"] for v in vols if v["src"] != "missing"]
    print("卷数", len(vols), "汉字", total, "缺失", missing)
    bu_count = {}
    for v in vols:
        bu_count[v["bu"]] = bu_count.get(v["bu"], 0) + 1
    print("部类分布:", bu_count)
    empty = [v["no"] for v in vols if len("".join(v["paras"])) < 50]
    print("疑似残卷(<50字):", empty[:30])


if __name__ == "__main__":
    main()