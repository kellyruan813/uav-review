# -*- coding: utf-8 -*-
"""从 PDF 全文中抽取关键要素，辅助填表"""
import glob, os, re, sys
from pypdf import PdfReader

BASE = r"D:\study\无人机\农业作业类型文献_2026-11-30"
PAT = {
 "平台": r"[^.]{0,90}(quadrotor|quadcopter|hexacopter|hexarotor|octocopter|multirotor|coaxial|fixed-wing|DJI [A-Za-z0-9 ]{2,12}|T30|T40|nanodrone)[^.]{0,90}\.",
 "载荷": r"[^.]{0,80}(\d+(?:\.\d+)?\s?(?:kg|g|L)\b)[^.]{0,80}\.",
 "机构": r"[^.]{0,80}(nozzle|spreader|centrifugal disc|gripper|end-effector|end effector|circular saw|manipulator|needle|blade)[^.]{0,80}\.",
 "建模": r"[^.]{0,70}(Lagrange|Newton[- ]Euler|Kane|Denavit|screw theory|quaternion|dynamic model)[^.]{0,70}\.",
 "控制": r"[^.]{0,70}(PID|MPC|model predictive|sliding mode|ADRC|impedance|backstepping|LQR|visual servoing|reinforcement learning)[^.]{0,70}\.",
 "实验": r"[^.]{0,70}(field test|field experiment|greenhouse|orchard|indoor|outdoor|wind tunnel)[^.]{0,70}\.",
 "指标": r"[^.]{0,80}(deposition|drift|coefficient of variation|uniformity|success rate|coverage|droplet density)[^.]{0,80}\.",
 "局限": r"[^.]{0,110}(limitation|limited to|future work|further research)[^.]{0,110}\.",
}

def text_of(path):
    try:
        r = PdfReader(path)
        return "\n".join((p.extract_text() or "") for p in r.pages[:8])
    except Exception as e:
        return ""

files = sorted(glob.glob(os.path.join(BASE, "0*", "*.pdf")))
for f in files:
    t = re.sub(r"\s+", " ", text_of(f))
    print("\n#### ", os.path.basename(f), len(t))
    for k, pat in PAT.items():
        hits = re.findall(pat, t, flags=re.I)
        seen, out = set(), []
        for m in re.finditer(pat, t, flags=re.I):
            s = m.group(0).strip()
            key = s[:60].lower()
            if key in seen:
                continue
            seen.add(key)
            out.append(s)
            if len(out) >= 2:
                break
        print(f"  [{k}]", " || ".join(x[:190] for x in out))
