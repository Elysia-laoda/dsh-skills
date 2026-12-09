# -*- coding: utf-8 -*-
"""按章拆分 docx/txt -> <book>/parts/<version>/partNN.txt

用法: python split_parts.py <book_dir> <source_file> <version_name>
章节标记: 行首匹配 part\\s*\\d+（大小写不敏感）。没有标记的整篇当一个 part。
"""
import os, re, sys

def read_source(path):
    if path.lower().endswith(".docx"):
        from docx import Document
        d = Document(path)
        return "\n".join(p.text for p in d.paragraphs)
    return open(path, encoding="utf-8").read()

def main():
    book, src, ver = sys.argv[1], sys.argv[2], sys.argv[3]
    text = read_source(src)
    lines = text.split("\n")
    idx = [(i, l.strip()) for i, l in enumerate(lines)
           if re.match(r"^part\s*\d+", l.strip(), re.I)]
    outdir = os.path.join(book, "parts", ver)
    os.makedirs(outdir, exist_ok=True)
    if not idx:
        open(os.path.join(outdir, "part01.txt"), "w", encoding="utf-8").write(text.strip() + "\n")
        print("no part marker; wrote single part01")
        return
    for j, (i, line) in enumerate(idx):
        end = idx[j + 1][0] if j + 1 < len(idx) else len(lines)
        n = int(re.search(r"\d+", line).group())
        body = "\n".join(lines[i:end]).strip()
        open(os.path.join(outdir, "part%02d.txt" % n), "w", encoding="utf-8").write(body + "\n")
    print("wrote", len(idx), "parts ->", outdir)

if __name__ == "__main__":
    main()
