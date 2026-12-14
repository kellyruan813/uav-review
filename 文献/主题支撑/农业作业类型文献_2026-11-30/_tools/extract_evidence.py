# -*- coding: utf-8 -*-
"""按字段抽取候选证据句：strong/weak 两级，过滤引用句，标注章节"""
import json, os, re, sys

BASE = r"D:\study\无人机\农业作业类型文献_2026-11-30"
TXT = os.path.join(BASE, "_cand", "text")
OUT = os.path.join(BASE, "_cand", "ev")
os.makedirs(OUT, exist_ok=True)

STRONG = {
    "mech": [r"\bconsists? of\b", r"\bcomposed of\b", r"\bequipped with\b", r"\bwas (designed|developed|built|constructed)\b",
             r"\bwe (designed|developed|built|present)\b", r"\bprototype\b", r"\bend[- ]effector\b",
             r"\bnozzle(s)? (was|were|is|are) (mounted|installed|arranged)\b", r"\bspray boom\b",
             r"\bseed metering\b", r"\bcentrifugal (spreader|disc)\b", r"\bgripper\b", r"\brobotic arm\b",
             r"\bmanipulator (is|was) \w+", r"\bsaw blade\b", r"\bcutting (device|mechanism)\b"],
    "contact": [r"\bcontact(s|ed|ing)? (with|the)\b", r"\bnon[- ]contact\b", r"\bwithout (touching|contact)\b",
                r"\bgrasp(s|ed|ing)?\b", r"\bgrip(s|ped|ping)?\b", r"\bcut(s|ting)? (the|through)\b",
                r"\bimpact(s|ed)? the\b", r"\bdetach(es|ed|ing)?\b", r"\bpull(s|ed|ing)? (the|down|out)\b",
                r"\bphysical interaction\b", r"\bno direct contact\b"],
    "payload": [r"\bpayload (of|capacity|weight|mass)\b", r"\bmounted (on|to|under|beneath)\b",
                r"\battached (to|under|beneath)\b", r"\bintegrated (into|with|on)\b",
                r"\btank (capacity|volume)\b", r"\b(\d+(\.\d+)?\s?(L|kg|g|litre|liter))\b.{0,30}(tank|payload|capacity)",
                r"\bcarrying capacity\b", r"\bunder[- ]slung\b", r"\bsuspended (below|under)\b",
                r"\bframe (is|was)\b", r"\bcarbon fib"], 
    "kinema": [r"\bdegrees? of freedom\b", r"\bDOF\b", r"\bworkspace\b", r"\bend[- ]effector (pose|position|orientation)\b",
               r"\bkinematic (model|analysis|equation)\b", r"\binverse kinematic", r"\bjoint (angle|space|torque)\b",
               r"\btrajectory (planning|tracking|generation)\b", r"\brotation (angle|speed|around)\b",
               r"\bmulti[- ]?joint\b", r"\bservo motor\b"],
    "control": [r"\bPID\b", r"\bMPC\b", r"\bsliding mode\b", r"\bfuzzy (logic|control)\b", r"\badaptive control",
                r"\bcontroller (was|is) (designed|developed|proposed)\b", r"\bclosed[- ]loop\b",
                r"\bbackstepping\b", r"\bimpedance control\b", r"\badmittance control\b",
                r"\bLQR\b", r"\bneural network\b", r"\bPWM\b", r"\bfeedback (control|loop)\b",
                r"\bdisturbance (observer|rejection)\b"],
    "exp": [r"\bfield (test|experiment|trial)s? (was|were)\b", r"\bexperiments? (was|were) (conducted|carried out|performed)\b",
            r"\bsimulation(s)? (was|were)\b", r"\blaboratory (test|experiment)", r"\bgreenhouse\b",
            r"\borchard\b", r"\bexperimental (results|validation|setup|platform)\b", r"\bbench test\b",
            r"\bindoor (test|experiment)", r"\bwind tunnel\b", r"\bplots? (were|was)\b"],
    "limit": [r"\blimitation(s)?\b", r"\bdrawback", r"\bfuture work\b", r"\bfurther (research|study|work|investigation)\b",
              r"\bnot (considered|addressed|evaluated|included)\b", r"\bremains? (to be|unclear|challeng)\b",
              r"\bshortcoming", r"\bonly (tested|validated|evaluated)\b", r"\black(s|ed) of\b"],
}

# 弱模式：结构描述类泛词，仅在没有 strong 时兜底
WEAK = {
    "mech": [r"\bdevice\b", r"\bmechanism\b", r"\bmodule\b", r"\bunit\b", r"\bassembly\b"],
    "payload": [r"\bpayload\b", r"\bmount", r"\battach", r"\bcarry\b"],
    "kinema": [r"\bkinemat", r"\bpose\b", r"\borientation\b", r"\bposition\b"],
    "control": [r"\bcontrol(ler|ling)?\b", r"\balgorithm\b"],
    "exp": [r"\bexperiment", r"\btest", r"\btrial\b", r"\bvalidation\b"],
    "limit": [r"\bhowever\b", r"\bconstrain", r"\bchalleng", r"\blimited\b"],
    "contact": [r"\bcontact\b", r"\binteract"],
}

SECT = re.compile(r"^\s*(\d{1,2})\.?\s*(Introduction|Materials? and Methods?|Methods?|"
                  r"Results?|Discussion|Conclusions?|Related Work|System Design|"
                  r"Experiment\w*|Background)\b", re.I)


LIG = {"\ufb01": "fi", "\ufb02": "fl", "\ufb00": "ff", "\ufb03": "ffi", "\ufb04": "ffl",
       "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-", "\u2014": "-"}


def norm(t):
    for k, v in LIG.items():
        t = t.replace(k, v)
    return re.sub(r"\s+", " ", t).strip().lower()


def sentences(text):
    for k, v in LIG.items():
        text = text.replace(k, v)
    t = re.sub(r"\s+", " ", text)
    t = re.sub(r"-\s+(?=[a-z])", "", t)          # 合并断词
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z(])", t)
    return [p.strip() for p in parts if 55 <= len(p.strip()) <= 900]


def is_ref_page(t):
    return bool(re.search(r"^\s*(References|REFERENCES|Bibliography)\s*$", t, re.M)) or \
        (t.count("https://doi") + t.count("doi.org") >= 4)


def cite_heavy(s):
    return len(re.findall(r"\[\d+(?:[,\-–]\s?\d+)*\]", s)) >= 2 or "et al." in s


def sections_of(doc):
    """页号 -> 最近章节名"""
    cur, out = "Front matter", {}
    for pg in doc["pages"]:
        found = None
        for line in pg["t"].splitlines():
            m = SECT.search(line.strip())
            if m and len(line.strip()) < 70:
                found = f"§{m.group(1)} {m.group(2).title()}"
        if found:
            cur = found
        out[pg["p"]] = cur
    return out


def figs_of(t):
    hits = re.findall(r"\b(Fig(?:ure)?\.?\s?\d{1,2}|Table\s?\d{1,2})\b", t)
    seen, out = set(), []
    for h in hits:
        k = re.sub(r"\s+", " ", h)
        if k.lower() not in seen:
            seen.add(k.lower())
            out.append(k)
    return out[:3]


def main(codes):
    for code in codes:
        src = os.path.join(TXT, code + ".json")
        if not os.path.exists(src):
            print("no text", code); continue
        doc = json.load(open(src, encoding="utf-8"))
        secmap = sections_of(doc)
        res = {}
        ref_from = None
        for pg in doc["pages"]:
            if ref_from is None and is_ref_page(pg["t"]):
                ref_from = pg["p"]
        for k in STRONG:
            strong, weak = [], []
            for pg in doc["pages"]:
                if ref_from and pg["p"] >= ref_from:
                    continue
                for s in sentences(pg["t"]):
                    if any(norm(x["s"])[:90] == norm(s)[:90] for x in strong + weak):
                        continue
                    if any(re.search(p, s, re.I) for p in STRONG[k]):
                        if len(strong) < 10 and not cite_heavy(s):
                            strong.append({"p": pg["p"], "sec": secmap.get(pg["p"], ""),
                                           "fig": figs_of(s + " " + pg["t"][:0]), "s": s})
                    elif k in WEAK and any(re.search(p, s, re.I) for p in WEAK[k]):
                        if len(weak) < 6 and not cite_heavy(s):
                            weak.append({"p": pg["p"], "sec": secmap.get(pg["p"], ""),
                                         "fig": figs_of(s), "s": s})
            res[k] = {"strong": strong, "weak": weak}
        json.dump({"code": code, "title": doc["title"], "n": doc["n"], "ref_from": ref_from, "ev": res},
                  open(os.path.join(OUT, code + ".json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print(code, {k: (len(v["strong"]), len(v["weak"])) for k, v in res.items()})


if __name__ == "__main__":
    codes = sys.argv[1:] or [f[:-5] for f in sorted(os.listdir(TXT))]
    main(codes)
