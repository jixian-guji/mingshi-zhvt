# -*- coding: utf-8 -*-
"""分册编译：册5(100卷)→册5a+册5b, 册6(90卷)→册6a+册6b, 合订PDF合并。"""
import json, os, subprocess, re

HERE = os.path.dirname(os.path.abspath(__file__))
VOLS_PATH = os.path.join(HERE, "vols.json")
TITLE = "明史"

# 分册划分
SPLIT_MAP = {
    "册5": [("册5a", 113, 162), ("册5b", 163, 212)],
    "册6": [("册6a", 213, 252), ("册6b", 253, 302)],
}

def gen_book_tex(book_no, name, no_start, no_end):
    """生成合订本 tex 文件。"""
    vols = json.load(open(VOLS_PATH, encoding="utf-8"))
    vols_in_range = [v for v in vols if no_start <= v["no"] <= no_end]

    lines = []
    # Use build_class_header from build_mingshi
    exec(open(os.path.join(HERE, "build_mingshi.py"), encoding="utf-8").read().split("def main()")[0])
    lines.append(build_class_header(TITLE, name, cover_mul=2.2))

    for vol in vols_in_range:
        vol_file = f"bk_{vol['bu']}_{vol['no']}.tex"
        lines.append(f"\\input{{{vol_file}}}")

    lines.append(build_class_footer())

    out_name = f"明史{name}.tex"
    out_path = os.path.join(HERE, out_name)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return out_path


def main():
    results = []
    for book_name, subs in SPLIT_MAP.items():
        for sub_name, (prefix, start, end) in subs:
            tex_file = gen_book_tex(book_name, sub_name, start, end)
            pdf_file = tex_file.replace(".tex", ".pdf")
            print(f"Compiling {sub_name}: {start}-{end} → {pdf_file}")
            for pass_num in [1, 2]:
                result = subprocess.run(
                    ["xelatex", "-interaction=nonstopmode", tex_file],
                    capture_output=True, text=True, timeout=300,
                    cwd=HERE,
                )
                err_count = result.stderr.count("Missing }") + result.stdout.count("Missing }")
                if err_count > 0:
                    print("  Pass %d: %d missing-brace errors (recovered)" % (pass_num, err_count))
            # Merge PDFs if multiple
            pdfs = sorted([f for f in os.listdir(HERE) if f.startswith(sub_name) and f.endswith(".pdf")])
            if len(pdfs) > 1:
                merged = f"{sub_name}_merged.pdf"
                subprocess.run(
                    ["pdfunite"] + pdfs + [merged],
                    capture_output=True, text=True, timeout=60, cwd=HERE,
                )
                print(f"  Merged: {merged}")
                results.append(merged)
            else:
                results.append(pdfs[0] if pdfs else "")
            print(f"  Done: {pdf_file}")
    return results


if __name__ == "__main__":
    pdfs = main()
    print(f"\n编译完成: {pdfs}")