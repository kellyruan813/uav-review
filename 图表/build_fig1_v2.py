# -*- coding: utf-8 -*-
"""图1 作业型飞行机器人发展与分类框架 —— 论文线条图风格（v2）"""
import io

W, H = 1600, 952
SER = "'Times New Roman','SimSun',serif"
SANS = "'Arial','Microsoft YaHei',sans-serif"
INK, SUB, FAINT = "#1b1b1b", "#4a4a4a", "#8a8a8a"
BLUE, BLUE_L, BLUE_D = "#7fb0d8", "#dcebf8", "#3d7ea8"

out = io.StringIO()
def w(s): out.write(s)

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def txt(x, y, s, size=11, fill=INK, anchor="start", family=SER, weight="normal", ls="0", style="normal"):
    w(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" fill="{fill}" '
      f'text-anchor="{anchor}" font-weight="{weight}" letter-spacing="{ls}" font-style="{style}">{esc(s)}</text>')

def box(x, y, ww, hh, stroke="#2b2b2b", fill="#ffffff", sw=0.9, rx=2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    w(f'<rect x="{x:.1f}" y="{y:.1f}" width="{ww:.1f}" height="{hh:.1f}" rx="{rx}" fill="{fill}" '
      f'stroke="{stroke}" stroke-width="{sw}"{d}/>')

def arrow(x1, y1, x2, y2, sw=0.9, color="#2b2b2b", dash=None, head="ar"):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    w(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{sw}"{d} marker-end="url(#{head})"/>')

def poly(pts, stroke="#2b2b2b", fill="none", sw=0.9):
    p = " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)
    w(f'<polygon points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>')

def line(x1, y1, x2, y2, sw=0.9, color="#2b2b2b", dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    w(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{sw}"{d}/>')

def circle(cx, cy, r, fill="#ffffff", stroke="#2b2b2b", sw=0.9):
    w(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

w(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
w('<defs>'
  '<marker id="ar" viewBox="0 0 10 10" refX="9.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
  '<path d="M0,0 L10,5 L0,10 z" fill="#2b2b2b"/></marker>'
  '<marker id="arG" viewBox="0 0 10 10" refX="9.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
  '<path d="M0,0 L10,5 L0,10 z" fill="#8a8a8a"/></marker>'
  '<linearGradient id="band" x1="0" y1="0" x2="1" y2="0">'
  '<stop offset="0" stop-color="#cfe2f3"/><stop offset="0.45" stop-color="#e6f0fa"/><stop offset="1" stop-color="#c9dff1"/></linearGradient>'
  '</defs>')
w(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')


# ---------- 无人机线稿 ----------
def uav(cx, cy, rotors="quad", arm=2, tool="grip", s=1.0, tilt=False):
    g = f'<g transform="translate({cx},{cy}) scale({s})">'
    w(g)
    if rotors == "quad":
        pos = [(-40, -14), (40, -14), (-30, 16), (30, 16)]
    elif rotors == "octo":
        pos = [(-58, -18), (-24, -24), (24, -24), (58, -18), (-50, 16), (-18, 24), (18, 24), (50, 16)]
    else:
        pos = [(-34, -16), (34, -16)]
    # 机臂
    for px, py in pos:
        line(0, 0, px, py, 0.9)
    # 旋翼
    for px, py in pos:
        w(f'<ellipse cx="{px}" cy="{py}" rx="13" ry="2.8" fill="none" stroke="#2b2b2b" stroke-width="0.9"/>')
        circle(px, py, 2.2, "#ffffff", "#2b2b2b", 0.9)
    # 机身
    w('<rect x="-13" y="-7" width="26" height="14" rx="6" fill="#f2f2f2" stroke="#2b2b2b" stroke-width="0.9"/>')
    # 机械臂
    x0, y0 = 10, 8
    pts = [(x0, y0), (x0 + 20, y0 + 22), (x0 + 6, y0 + 42), (x0 + 22, y0 + 54)]
    for i in range(arm):
        if i + 1 < len(pts):
            line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 1.4)
            circle(pts[i + 1][0], pts[i + 1][1], 2.6, "#ffffff", "#2b2b2b", 1.0)
    ex, ey = pts[min(arm, len(pts) - 1)]
    if tool == "grip":
        line(ex - 4, ey, ex - 8, ey + 10, 1.0)
        line(ex + 4, ey, ex + 8, ey + 10, 1.0)
    elif tool == "tool":
        line(ex, ey, ex, ey + 12, 1.6)
    elif tool == "dual":
        line(ex - 6, ey, ex - 12, ey + 9, 1.0)
        line(ex + 6, ey, ex + 12, ey + 9, 1.0)
    w('</g>')


# ============ A 代际演进 ============
AX, AW, AG = 58, 356, 20
AY, AH = 46, 186
gens = [
    ("2014–2018", "直升机 / 常规四旋翼", "少自由度臂 + 刚性连杆", "动捕定位，机上无感知", "15 条 · 累计 10%", 0.101, "quad", 1, "tool"),
    ("2019–2021", "室外 GNSS 通用平台", "6/7 DoF 刚性与柔顺臂", "机上标记视觉，地面站规划", "28 条 · 累计 29%", 0.291, "quad", 3, "grip"),
    ("2022–2024", "全驱动、多向推力平台", "多臂、超冗余、变形机体", "无标记感知，机载 SLAM", "63 条 · 累计 71%", 0.709, "octo", 3, "dual"),
    ("2025–2026", "栖息、空地两栖、倾转", "长臂与柔性末端", "无 GNSS 自主决策", "42 条 · 累计 100%", 1.0, "quad", 3, "grip"),
]
for i, (yr, l1, l2, l3, cnt, frac, rot, arm, tool) in enumerate(gens):
    x = AX + i * (AW + AG)
    box(x, AY, AW, AH, "#5f5f5f", "#ffffff", 0.8, 8, "4 4")
    uav(x + 78, AY + 58, rot, arm, tool, 0.92, tilt=(i == 3))
    txt(x + 150, AY + 34, yr, 10, FAINT, "start", SANS)
    txt(x + 150, AY + 54, l1, 10.5, INK)
    txt(x + 150, AY + 72, l2, 10.5, INK)
    txt(x + 150, AY + 90, l3, 10.5, INK)
    # 进度条
    by, bw2 = AY + 126, AW - 40
    txt(x + 20, by - 6, "0%", 7.5, FAINT, "start", SANS)
    txt(x + 20 + bw2, by - 6, "100%", 7.5, FAINT, "end", SANS)
    box(x + 20, by, bw2, 8, "#b9c9d6", "#f4f8fb", 0.6, 1)
    w(f'<rect x="{x+20:.1f}" y="{by}" width="{bw2*frac:.1f}" height="8" rx="1" fill="{BLUE}" stroke="none"/>')
    box(x + 20, by, bw2, 8, "#b9c9d6", "none", 0.6, 1)
    txt(x + 20, by + 26, "累计文献 / 专利占比", 9.5, SUB)
    txt(x + AW - 20, by + 26, cnt, 9.5, SUB, "end", SANS)

# 代际箭头带
BY, BH = 250, 30
bx0, bx1 = AX - 2, AX + 4 * (AW + AG) - AG + 2
w(f'<rect x="{bx0}" y="{BY}" width="{bx1-bx0}" height="{BH}" fill="url(#band)" stroke="none"/>')
names = ["第一代　能接触", "第二代　能作业", "第三代　能自主", "新一代　能协同"]
for i, nm in enumerate(names):
    x = AX + i * (AW + AG)
    if i > 0:
        poly([(x - 22, BY), (x - 4, BY), (x + 12, BY + BH / 2), (x - 4, BY + BH), (x - 22, BY + BH), (x - 6, BY + BH / 2)],
             "#ffffff", "#ffffff", 0.8)
        poly([(x - 22, BY), (x - 4, BY), (x + 12, BY + BH / 2), (x - 4, BY + BH), (x - 22, BY + BH), (x - 6, BY + BH / 2)],
             "#a9c6dd", "none", 0.8)
    txt(x + AW / 2 + 6, BY + 20, nm, 11.5, "#204d6d", "middle", SER, "bold", "1")

# ============ B 分类框架 ============
box(52, 292, 1482, 400, "#9a9a9a", "#ffffff", 0.8, 2, "5 4")
txt(70, 316, "分类框架", 12, INK, "start", SER, "bold")
txt(140, 316, "同一台机器可从五个维度定位，维度之间由任务串起来", 9.5, FAINT, "start", SER)
rows = [
    ("① 任务层", "Task", [
        ("抓取搬运", "P&P"), ("接触检测", "管壁 / 桥梁"), ("装配", "构件对接"),
        ("停靠栖息", "杆 / 缆 / 壁面"), ("喷洒播撒", "植保 · 变量"), ("吊挂运输", "单摆 / 双摆"),
        ("多机协同", "刚性 / 缆索 / 分布式")]),
    ("② 平台层", "Platform", [
        ("直升机 HL", "UDT · 高载重"), ("涵道风扇 DF", "UDT · 室内"), ("平行旋翼 ParP", "4/6/8 旋翼 · 主流"),
        ("倾转旋翼 TedP", "FA / OA / OD"), ("可倾转 TableP", "2–8 舵机"), ("变形机体", "变惯量 · 抱持")]),
    ("③ 机构层", "Manipulator", [
        ("串联臂", "1–7 DoF"), ("并联 / Delta", "低惯量 · 小行程"), ("单连杆 · 伸缩", "接触力作业"),
        ("双臂 / 长臂", "扰动补偿"), ("蛇形超冗余", "狭窄空间"), ("被动 / 专用末端", "三态夹爪 · 喷头")]),
    ("④ 感知与规划", "Perception & Planning", [
        ("定位与建图", "动捕 → GNSS / 信标 → 机载 SLAM"),
        ("视觉感知", "标记 → 无标记；IBVS 视觉伺服"),
        ("规划", "地面站离线 → 机载实时反应")]),
    ("⑤ 控制层", "Control", [
        ("位置控制", "几何 / PD"), ("全驱动", "推力矢量"), ("柔顺控制", "阻抗 / 导纳"),
        ("力位混合", "接触力跟踪"), ("MPC / 学习", "NMPC · 强化学习")]),
]
ry0, rh, rgap = 346, 58, 9
for ri, (nm, en, items) in enumerate(rows):
    y = ry0 + ri * (rh + rgap)
    txt(186, y + 24, nm, 11.5, INK, "end", SER, "bold")
    txt(186, y + 40, en, 8, FAINT, "end", SANS)
    cx0, cwt = 200, 1310
    n = len(items)
    gap = 8 if n >= 6 else 14
    iw = (cwt - gap * (n - 1)) / n
    for ii, (t, s) in enumerate(items):
        ix = cx0 + ii * (iw + gap)
        box(ix, y, iw, rh, "#3a3a3a", "#f6f8fa" if ri == 0 else "#ffffff", 0.9, 1)
        txt(ix + iw / 2, y + 26, t, 11.5, INK, "middle", SER, "bold")
        txt(ix + iw / 2, y + 43, s, 8.8, SUB, "middle", SANS)

# 右侧耦合回路虚线
rgt = 1524
ytop = ry0 + 10
ybot = ry0 + 4 * (rh + rgap) + rh - 10
w(f'<path d="M{rgt},{ybot} L{rgt+8},{ybot} L{rgt+8},{ytop} L{rgt},{ytop}" fill="none" stroke="#8a8a8a" stroke-width="0.8" stroke-dasharray="5 4" marker-end="url(#arG)"/>')
txt(rgt + 4, (ytop + ybot) / 2 - 74, "", 8)

# ============ C 适配链路 ============
box(52, 704, 1482, 174, "#9a9a9a", "#ffffff", 0.8, 2, "5 4")
txt(70, 728, "适配链路", 12, INK, "start", SER, "bold")
txt(140, 728, "任务需求一路传导到控制器，构型一旦确定，任务范围又被反向划定", 9.5, FAINT, "start", SER)
chain = [
    ("任务需求", ["接触力 / 位姿容差 / 节拍", "植保看窗口，接触看容差"]),
    ("力学约束", ["接触冲击峰值、可达域", "刚度与缓冲行程需求"]),
    ("构型参数", ["DoF、刚度、行程、容差", "决定是否被动柔顺"]),
    ("控制需求", ["带宽、鲁棒性、时延", "柔性够则带宽可降"]),
]
cy0, chh, cw, cgap = 748, 60, 320, 42
for i, (t, lines) in enumerate(chain):
    x = 92 + i * (cw + cgap)
    box(x, cy0, cw, chh, "#2b2b2b", "#ffffff", 1.0, 1)
    txt(x + cw / 2, cy0 + 22, t, 12, INK, "middle", SER, "bold")
    for j, ln in enumerate(lines):
        txt(x + cw / 2, cy0 + 39 + j * 13, ln, 8.8, SUB, "middle", SANS)
    if i < 3:
        arrow(x + cw + 10, cy0 + chh / 2, x + cw + cgap - 10, cy0 + chh / 2, 1.0)

x_last = 92 + 3 * (cw + cgap) + cw
fy = 830
w(f'<path d="M{x_last-150},{cy0+chh} L{x_last-150},{fy} L{92+cw/2},{fy} L{92+cw/2},{cy0+chh+6}" '
  f'fill="none" stroke="#8a8a8a" stroke-width="0.9" stroke-dasharray="5 4" marker-end="url(#arG)"/>')
w(f'<rect x="640" y="{fy-9}" width="320" height="18" fill="#ffffff"/>')


notes = ["（1）自由度多并不等于作业能力强", "（2）耦合只发生在接触的那一小段", "（3）构型强并不等于任务完成度高"]
for i, s in enumerate(notes):
    txt(80 + i * 480, 860, s, 10.5, SUB, "start", SER)

# ============ 图题 ============
txt(W / 2, 906, "图 1.  作业型飞行机器人发展与分类框架", 15, INK, "middle", SER, "bold")
txt(W / 2, 926, "数据来源：Ollero et al., IEEE T-RO 2022（Table I–III）；本组文献与专利汇总表 148 条（2014–2026）。"
                "代际年份按文献量分布划分，条形为该区间条目数占全量的累计比例。", 9, FAINT, "middle", SER)

w('</svg>')
svg = out.getvalue()
open(r"D:\study\无人机\图表\图1_作业型无人机发展与分类框架_v2.svg", "w", encoding="utf-8").write(svg)
print("ok", len(svg))
