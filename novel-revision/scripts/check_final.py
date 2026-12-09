# -*- coding: utf-8 -*-
"""定稿自检

用法: python check_final.py <book_dir>
输出每章：字数/目标/句长/对话%/破折号/比况词/禁用句式，并标记超标的章。
"""
import os, re, sys, json

BOOK = sys.argv[1] if len(sys.argv) > 1 else "."
FIN = os.path.join(BOOK, "final")
met = {}
mp = os.path.join(BOOK, "analysis", "metrics.json")
if os.path.exists(mp):
    met = {r["part"]: r for r in json.load(open(mp, encoding="utf-8"))}

BAD = {
    "不是而是": r"不是[^。！？\n]{0,20}?而是",
    "断言": r"(说白了|本质上|说到底|归根结底|先说结论|先说一句|想象一下|手术刀般|最硬核|最直白)",
    "成品句": r"(空气(仿佛|像是)?凝固|时间(仿佛|像是)?静止|冷汗(浸透|湿透))",
}

def strip_div(t):
    return "\n".join(l for l in t.split("\n") if not re.fullmatch(r"[\s—\-─=*·＊]+", l))

def main():
    print("part 字数  目标   句长 话% 破折 比况 | 标记")
    bad = 0
    for f in sorted(os.listdir(FIN)):
        m = re.match(r"part(\d+)\.txt$", f)
        if not m: continue
        n = int(m.group(1))
        raw = open(os.path.join(FIN, f), encoding="utf-8").read()
        head = raw.split("\n", 1)[0]
        is_appendix = ("附页" in head) or ("时间之外的记忆" in head)
        body = strip_div(raw.split("\n", 1)[1] if "\n" in raw else raw)
        c = len(re.sub(r"\s", "", body))
        sents = [x for x in re.split(r"[。！？!?\n]", body) if len(x.strip()) > 1]
        avg = sum(len(x) for x in sents) / max(len(sents), 1)
        dlg = sum(len(x) for x in re.findall(r"“[^”]*”", body))
        dash = len(re.findall("——", body))
        sim = len(re.findall(r"(仿佛|像是|似乎|宛如|好似)", body))
        flags = []
        if is_appendix:
            for k, p in BAD.items():
                if re.search(p, body): flags.append(k)
            print("%4d %5d %6s %5.1f %4.0f %4d %4d | 附页 %s" % (n, c, "-", avg, 0, dash, sim, ",".join(flags)))
            continue
        t = met.get(n, {}).get("target")
        if t and abs(c - t) / t > 0.15: flags.append("字数")
        if avg > 22: flags.append("句长")
        if c and dlg / c < 0.20: flags.append("对话少")
        if c and dash / c * 1000 > 0.8: flags.append("破折号")
        if c and sim / c * 1000 > 0.6: flags.append("比况")
        for k, p in BAD.items():
            if re.search(p, body): flags.append(k)
        if flags: bad += 1
        print("%4d %5d %6s %5.1f %4.0f %4d %4d | %s" % (
            n, c, t or "-", avg, dlg / max(c, 1) * 100, dash, sim, ",".join(flags)))
    print("\n有问题的章：", bad)

if __name__ == "__main__":
    main()