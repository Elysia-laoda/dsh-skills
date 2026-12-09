# -*- coding: utf-8 -*-
"""版本对照统计 + 每章 target

用法: python style_stats.py <book_dir> [版本名...]
默认扫 parts/ 下所有子目录。输出对照表，并写 analysis/metrics.json（以第一个版本为底本算 target）。
"""
import os, re, sys, json

BOOK = sys.argv[1] if len(sys.argv) > 1 else "."
PATS = {
    "simile": r"(仿佛|像是|似乎|宛如|好似)",
    "dash": r"——",
    "notbut": r"不是[^。！？\n]{0,20}?而是",
    "claim": r"(说白了|本质上|说到底|归根结底|先说结论|先说一句|想象一下|手术刀般|最硬核|最直白)",
}

def load(ver):
    d = os.path.join(BOOK, "parts", ver)
    out = {}
    if not os.path.isdir(d): return out
    for f in sorted(os.listdir(d)):
        m = re.match(r"part(\d+)\.txt$", f)
        if m:
            out[int(m.group(1))] = open(os.path.join(d, f), encoding="utf-8").read()
    return out

def strip_div(t):
    return "\n".join(l for l in t.split("\n") if not re.fullmatch(r"[\s—\-─=*·＊]+", l))

def metrics(t):
    t = strip_div(t)
    c = len(re.sub(r"\s", "", t))
    sents = [x for x in re.split(r"[。！？!?\n]", t) if len(x.strip()) > 1]
    avg = sum(len(x) for x in sents) / max(len(sents), 1)
    dlg = sum(len(x) for x in re.findall(r"“[^”]*”", t))
    r = {"chars": c, "avg": round(avg, 1), "dialog": round(dlg / max(c, 1) * 100, 1)}
    for k, p in PATS.items():
        n = len(re.findall(p, t))
        r[k] = n
        r[k + "_p1k"] = round(n / max(c, 1) * 1000, 2)
    return r

def main():
    vers = sys.argv[2:] or [d for d in sorted(os.listdir(os.path.join(BOOK, "parts")))
                            if os.path.isdir(os.path.join(BOOK, "parts", d))]
    data = {v: load(v) for v in vers}
    print("%-8s %8s %6s %6s | %6s %6s %6s %6s" % ("版本", "字数", "句长", "对话%", "比况", "比况/千", "破折", "不是而"))
    for v, parts in data.items():
        txt = "".join(parts.values())
        m = metrics(txt)
        print("%-8s %8d %6.1f %6.1f | %6d %6.2f %6d %6d" % (
            v, m["chars"], m["avg"], m["dialog"], m["simile"], m["simile_p1k"], m["dash"], m["notbut"]))

    base = data.get(vers[0], {})
    rows = []
    for n, t in sorted(base.items()):
        c = len(re.sub(r"\s", "", strip_div(t)))
        rows.append({"part": n, "v1_chars": c, "target": min(max(int(c * 1.35), 1500), 3500)})
    os.makedirs(os.path.join(BOOK, "analysis"), exist_ok=True)
    json.dump(rows, open(os.path.join(BOOK, "analysis", "metrics.json"), "w"), ensure_ascii=False, indent=1)
    print("\nmetrics.json 已写：", len(rows), "章，总 target", sum(r["target"] for r in rows))

if __name__ == "__main__":
    main()
