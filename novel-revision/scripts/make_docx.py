# -*- coding: utf-8 -*-
"""A5 定稿装配

用法: python make_docx.py <book_dir> [输出路径]
约定:
  final/part00.txt     卷首（书名/主角/时间线），可无
  final/partNN.txt     正文，首行 "partN 标题"；标题里含"附页"或 "时间之外的记忆" 的渲染成附页
  含 "·完" 的行居中加粗
装配后在 Word 里更新目录域（TOC）才会出现页码。
"""
import os, re, sys
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BOOK = sys.argv[1] if len(sys.argv) > 1 else "."
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(BOOK, "定稿.docx")
FIN = os.path.join(BOOK, "final")

def set_font(run, name="宋体", size=10.5, bold=False):
    run.font.name = name; run.font.size = Pt(size); run.bold = bold
    run._element.rPr.rFonts.set(qn('w:eastAsia'), name)

def page_field(par):
    r = par.add_run()
    f = OxmlElement('w:fldSimple'); f.set(qn('w:instr'), 'PAGE')
    r._element.addnext(f)

def toc_field(doc):
    p = doc.add_paragraph()
    r1 = p.add_run(); e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), 'begin'); r1._r.append(e)
    r2 = p.add_run(); it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve')
    it.text = ' TOC \\o "1-1" \\h \\z \\u '; r2._r.append(it)
    r3 = p.add_run(); e2 = OxmlElement('w:fldChar'); e2.set(qn('w:fldCharType'), 'separate'); r3._r.append(e2)
    r4 = p.add_run("（在 Word 中更新目录）"); r4.font.size = Pt(9)
    r5 = p.add_run(); e3 = OxmlElement('w:fldChar'); e3.set(qn('w:fldCharType'), 'end'); r5._r.append(e3)

def split_title(t):
    t = t.strip()
    if not t: return ("", "")
    if " " in t:
        a, b = t.split(" ", 1); return (a.strip(), b.strip())
    heads = ("楼梯口", "一楼", "二楼", "三楼", "生部", "死部", "大厅", "牢房", "走廊", "厕所")
    if t.startswith(heads) or (("（" in t) and ("年" in t)): return ("", t)
    return (t, "")

def main():
    doc = Document()
    s = doc.sections[0]
    s.page_width, s.page_height = Cm(14.8), Cm(21.0)
    s.top_margin = s.bottom_margin = Cm(2.0); s.left_margin = s.right_margin = Cm(1.9)
    st = doc.styles['Normal']; st.font.name = '宋体'; st.font.size = Pt(10.5)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    st.paragraph_format.line_spacing = 1.5; st.paragraph_format.space_after = Pt(0)

    # 书名页
    for _ in range(5): doc.add_paragraph()
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(p.add_run(os.environ.get("BOOK_TITLE", "书　名")), "黑体", 26, True)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(18)
    set_font(p.add_run(os.environ.get("BOOK_SUBTITLE", "第一卷")), "黑体", 13)

    s2 = doc.add_section(WD_SECTION.NEW_PAGE)
    s2.footer.is_linked_to_previous = False
    fp = s2.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER; page_field(fp)

    files = sorted(f for f in os.listdir(FIN) if re.match(r"part\d+\.txt$", f))
    num = lambda f: int(re.findall(r"\d+", f)[0])

    if "part00.txt" in files:
        for line in [l.strip() for l in open(os.path.join(FIN, "part00.txt"), encoding="utf-8")]:
            if not line: doc.add_paragraph(); continue
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if len(line) <= 30 else WD_ALIGN_PARAGRAPH.LEFT
            bold = line.startswith("《") or line.startswith("时间之外的记忆")
            set_font(p.add_run(line), "黑体" if bold else "宋体", 12 if bold else 10.5, bold)
        doc.add_page_break()

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    set_font(p.add_run("目　录"), "黑体", 15, True)
    toc_field(doc); doc.add_page_break()

    for f in files:
        n = num(f)
        if n == 0: continue
        lines = [l.rstrip() for l in open(os.path.join(FIN, f), encoding="utf-8").read().split("\n")]
        head = lines[0].strip()
        m = re.match(r"part\s*(\d+)\s*(.*)", head, re.I)
        raw = (m.group(2).strip() if m else "")
        app = ("附页" in raw) or ("时间之外的记忆" in raw)
        if app:
            h1 = "附页　" + raw.replace("附页·", "").replace("附页", "").strip(); sub = ""
        else:
            title, sub = split_title(raw)
            h1 = ("第%d章　%s" % (n, title)) if title else ("第%d章" % n)
        hp = doc.add_paragraph(); hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        hp.paragraph_format.space_before = Pt(16); hp.paragraph_format.space_after = Pt(2)
        hp.style = doc.styles['Heading 1']
        set_font(hp.add_run(h1), "黑体", 14, True)
        if sub:
            sp = doc.add_paragraph(); sp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            sp.paragraph_format.space_after = Pt(12)
            set_font(sp.add_run(sub), "楷体", 9.5)
        else:
            hp.paragraph_format.space_after = Pt(12)

        for line in lines[1:]:
            t = line.strip()
            if not t: continue
            if re.fullmatch(r"[\s—\-─=*·＊]+", t):
                sp = doc.add_paragraph(); sp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                set_font(sp.add_run("＊"), "宋体", 10); continue
            if re.match(r"^[一二三四五六七八九十]+、", t):
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(10); p.paragraph_format.space_after = Pt(4)
                set_font(p.add_run(t), "黑体", 11.5, True); continue
            if t.startswith("时间之外的记忆"):
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(12); p.paragraph_format.space_after = Pt(6)
                set_font(p.add_run(t), "黑体", 11.5, True); continue
            if "·完" in t:
                p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(18)
                set_font(p.add_run(t), "黑体", 11, True); continue
            p = doc.add_paragraph()
            p.paragraph_format.first_line_indent = Pt(21)
            p.paragraph_format.line_spacing = 1.5
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            set_font(p.add_run(t), "宋体", 10.5)

    doc.save(OUT)
    print(OUT)

if __name__ == "__main__":
    main()
