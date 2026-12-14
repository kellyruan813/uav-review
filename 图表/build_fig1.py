# -*- coding: utf-8 -*-
"""生成《作业型飞行机器人发展与分类框架》图（SVG）"""
import io

W, H = 1600, 1064
FONT = "'Microsoft YaHei','Microsoft YaHei UI',Segoe UI,Arial,sans-serif"

C = {
    "ink":   "#20303f",
    "ink2":  "#41535f",
    "gray":  "#7c8a95",
    "line":  "#c9d4dd",
    "blue":  ("#e8f1fb", "#a9c7e6", "#2f6ea8"),
    "orange":("#fdeee0", "#eec092", "#a9611f"),
    "green": ("#e6f4ea", "#9bc9ac", "#2f7a4d"),
    "purple":("#ece9f7", "#b3a9d9", "#54458f"),
    "pink":  ("#fbe9ea", "#dfa8ab", "#9c3b40"),
    "slate": ("#f2f5f8", "#b9c6d1", "#4a5b68"),
}

out = io.StringIO()
def w(s): out.write(s)

def rrect(x, y, ww, hh, fill, stroke, rx=8, sw=1.4, dash=None, op=1.0):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    w(f'<rect x="{x:.1f}" y="{y:.1f}" width="{ww:.1f}" height="{hh:.1f}" rx="{rx}" '
      f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d} opacity="{op}"/>')

def esc(s):
    return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

def txt(x, y, s, size=13, fill="#20303f", anchor="middle", weight="normal", ls="0"):
    w(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" '
      f'fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" letter-spacing="{ls}">{esc(s)}</text>')

def iso(x, y, ww, hh, dx, dy, face, top, side, stroke, sw=1.4):
    w(f'<polygon points="{x},{y} {x+dx},{y-dy} {x+ww+dx},{y-dy} {x+ww},{y}" fill="{top}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>')
    w(f'<polygon points="{x+ww},{y} {x+ww+dx},{y-dy} {x+ww+dx},{y+hh-dy} {x+ww},{y+hh}" fill="{side}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>')
    w(f'<rect x="{x}" y="{y}" width="{ww}" height="{hh}" fill="{face}" stroke="{stroke}" stroke-width="{sw}"/>')

w(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
w('<defs>'
  '<marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
  '<path d="M0,0 L10,5 L0,10 z" fill="#6f8496"/></marker>'
  '<marker id="arB" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
  '<path d="M0,0 L10,5 L0,10 z" fill="#2f6ea8"/></marker>'
  '<linearGradient id="band" x1="0" y1="0" x2="1" y2="0">'
  '<stop offset="0" stop-color="#dcebf9"/><stop offset="0.5" stop-color="#e9f2fb"/><stop offset="1" stop-color="#dbeaf7"/></linearGradient>'
  '</defs>')
w(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')

# ============ A. 代际演进 ============
txt(84, 62, "A　代际演进：平台、机构、感知、规划四条线同步升级", 18, C["ink"], "start", "bold")

blocks = [
    ("第一代", "2010–2014", "能接触", "blue", [
        "直升机 / 常规四旋翼",
        "少自由度臂、刚性连杆",
        "动捕定位，机上无感知",
        "无规划，全程人工操作"]),
    ("第二代", "2015–2018", "能作业", "orange", [
        "室内外通用平台，GNSS",
        "6/7 DoF 刚性 / 柔顺臂",
        "机上标记视觉，地面站规划",
        "出现双臂与并联（Delta）臂"]),
    ("第三代", "2019–2022", "能自主", "green", [
        "全驱动、多向推力平台",
        "多臂、超冗余、变形机体",
        "无标记感知 + 机载 SLAM",
        "机载实时规划与反应式控制"]),
    ("新一代", "2022 –", "能协同", "purple", [
        "栖息、空地两栖、倾转旋翼",
        "长航时与安全人机交互",
        "无 GNSS 可靠自主决策",
        "多机与人的协同作业"]),
]

bx0, bw, bgap = 84, 336, 30
bys, bh = 84, 124
coords = []
for i, (g, yr, cap, ck, lines) in enumerate(blocks):
    x = bx0 + i * (bw + bgap)
    face, side, dark = C[ck]
    top = dark + ""
    iso(x, bys, bw, bh, 16, 13, face, "#f7fbff", "#eef5fc", side)
    # 标题条
    w(f'<rect x="{x}" y="{bys}" width="{bw}" height="30" fill="{dark}" opacity="0.10"/>')
    txt(x + 14, bys + 21, g, 13.5, dark, "start", "bold")
    txt(x + bw - 14, bys + 21, yr, 12, C["gray"], "end")
    for j, ln in enumerate(lines):
        txt(x + 14, bys + 52 + j * 20, ln, 12, C["ink2"], "start")
    coords.append((x, dark))

# 演进条
band_y, band_h = 232, 40
w(f'<rect x="{bx0-6}" y="{band_y}" width="{bx0+4*(bw+bgap)-6-bx0+6:.1f}" height="{band_h}" fill="url(#band)" stroke="#bcd5ea" stroke-width="1.2"/>')
for i, (g, yr, cap, ck, lines) in enumerate(blocks):
    x = bx0 + i * (bw + bgap)
    if i > 0:
        w(f'<polygon points="{x-6},{band_y} {x+14},{band_y} {x+2},{band_y+band_h/2} {x+14},{band_y+band_h} {x-6},{band_y+band_h} {x+6},{band_y+band_h/2}" fill="#ffffff" stroke="#bcd5ea" stroke-width="1"/>')
    txt(x + bw / 2, band_y + 25, cap, 14, "#2f6ea8", "middle", "bold", ls="2")

# ============ B. 分类框架 ============
txt(84, 306, "B　分类框架：五个维度看同一台机器", 18, C["ink"], "start", "bold")
bx, by, bwd, bht = 66, 318, 1468, 396
rrect(bx, by, bwd, bht, "#fcfdfe", "#cfdae3", 10, 1.3, "7 6")

rows = [
    ("① 平台层", "Platform", "blue", [
        ("直升机 HL", "高载重 · UDT · 早期"),
        ("涵道风扇 DF", "UDT · 室内接触"),
        ("平行旋翼 ParP", "4/6/8 旋翼 · 主流"),
        ("倾转旋翼 TedP", "FA / OA / OD"),
        ("可倾转 TableP", "2–8 个可转舵机"),
        ("变形机体 / 多机", "变惯量 · 缆索连接")]),
    ("② 机构层", "Manipulator", "orange", [
        ("串联臂", "1–7 DoF · 上臂—前臂"),
        ("并联 / Delta", "低惯量 · 小工作空间"),
        ("单连杆 · 伸缩", "接触力作业"),
        ("双臂 / 长臂", "扰动补偿 · 远距作业"),
        ("蛇形超冗余", "穿越狭窄空间"),
        ("被动 / 专用末端", "三态夹爪 · 喷头")]),
    ("③ 感知与规划", "Perception", "green", [
        ("定位", "动捕 → GNSS / 信标 → SLAM"),
        ("视觉", "标记 → 无标记"),
        ("视觉伺服", "IBVS / 混合伺服"),
        ("规划", "地面站 → 机载实时反应")]),
    ("④ 控制层", "Control", "pink", [
        ("位置控制", "几何 / PD·无模型"),
        ("全驱动", "推力矢量·六自由度"),
        ("柔顺控制", "阻抗 / 导纳"),
        ("力位混合", "接触力跟踪"),
        ("MPC / 学习", "NMPC·强化学习")]),
    ("⑤ 任务层", "Task", "purple", [
        ("抓取搬运", "P&P"),
        ("接触检测", "管壁 / 桥梁"),
        ("装配", "构件对接"),
        ("停靠栖息", "杆 / 缆 / 壁面"),
        ("喷洒播撒", "植保 · 变量"),
        ("吊挂运输", "单摆 / 双摆"),
        ("多机协同", "刚性 / 缆索 / 分布式")]),
]

row_y0, row_h, row_gap = 332, 64, 11
cx0, cw_total = 214, 1300
for ri, (name, en, ck, items) in enumerate(rows):
    y = row_y0 + ri * (row_h + row_gap)
    face, side, dark = C[ck]
    # 左侧层名
    rrect(86, y, 112, row_h, dark, dark, 7, 0)
    txt(142, y + 27, name, 13, "#ffffff", "middle", "bold")
    txt(142, y + 46, en, 9.5, "#ffffff", "middle")
    # 内容框
    n = len(items)
    gap = 10 if n >= 6 else (12 if n == 5 else 14)
    iw = (cw_total - gap * (n - 1)) / n
    for ii, (t, s) in enumerate(items):
        ix = cx0 + ii * (iw + gap)
        rrect(ix, y, iw, row_h, face, side, 6, 1.2)
        w(f'<rect x="{ix:.1f}" y="{y}" width="{iw:.1f}" height="3" rx="1.5" fill="{dark}" opacity="0.55"/>')
        txt(ix + iw / 2, y + 27, t, 13.2, dark, "middle", "bold")
        txt(ix + iw / 2, y + 47, s, 10.4, C["gray"], "middle")

# ============ C. 适配链路 ============
txt(84, 754, "C　适配链路：任务需求如何一路传导到控制器", 18, C["ink"], "start", "bold")
cxx, cyy, cww, chh = 66, 766, 1468, 214
rrect(cxx, cyy, cww, chh, "#fcfdfe", "#cfdae3", 10, 1.3, "7 6")

chain = [
    ("任务需求", "blue", ["接触力 / 位姿容差", "作业节拍 / 环境"]),
    ("力学约束", "orange", ["冲击力峰值", "可达域 · 刚度需求"]),
    ("构型参数", "green", ["DoF · 刚度", "行程 · 容差"]),
    ("控制需求", "pink", ["带宽 · 鲁棒性", "接触检测时延"]),
]
cy0, ch2, cw2, cgap = 786, 78, 310, 40
cpos = []
for i, (t, ck, lines) in enumerate(chain):
    x = 90 + i * (cw2 + cgap)
    face, side, dark = C[ck]
    rrect(x, cy0, cw2, ch2, face, side, 8, 1.4)
    txt(x + cw2 / 2, cy0 + 24, t, 13.5, dark, "middle", "bold")
    for j, ln in enumerate(lines):
        txt(x + cw2 / 2, cy0 + 45 + j * 18, ln, 10.5, C["ink2"], "middle")
    cpos.append((x, dark))
    if i < 3:
        ax = x + cw2 + 6
        w(f'<line x1="{ax}" y1="{cy0+ch2/2}" x2="{ax+cgap-12}" y2="{cy0+ch2/2}" stroke="#6f8496" stroke-width="1.6" marker-end="url(#ar)"/>')

# 反馈虚线
fy = 892
x_last = cpos[3][0] + cw2 / 2
x_first = cpos[0][0] + cw2 / 2
w(f'<path d="M{x_last},{cy0+ch2} L{x_last},{fy} L{x_first},{fy} L{x_first},{cy0+ch2+8}" fill="none" stroke="#8fa0ad" stroke-width="1.4" stroke-dasharray="6 5" marker-end="url(#ar)"/>')
w(f'<rect x="{x_first+330}" y="{fy-11}" width="470" height="22" fill="#fcfdfe"/>')
txt(x_first + 340 + 235, fy + 4, "构型一旦确定，任务范围也被反向划定", 10.5, C["gray"], "middle")

# 三条判断
judg = [
    "自由度多 ≠ 作业能力强",
    "耦合只发生在接触的那一小段",
    "构型强 ≠ 任务完成度高",
]
jy, jh, jw, jgap = 916, 46, 400, 22
for i, s in enumerate(judg):
    x = 84 + i * (jw + jgap) + 60
    rrect(x, jy, jw, jh, "#f6f8fa", "#cfdae3", 22, 1.2)
    txt(x + 30, jy + 29, f"0{i+1}", 12, "#2f6ea8", "middle", "bold")
    txt(x + 52, jy + 29, s, 12, C["ink2"], "start")

# ============ 图题 ============
txt(W / 2, 1024, "图 1　作业型飞行机器人发展与分类框架", 17, C["ink"], "middle", "bold")
txt(W / 2, 1048, "资料来源：Ollero 等，IEEE T-RO 2022（Table I–III）；148 条文献 / 专利汇总表（2014–2026）。年份区间按文献分布约取。",
    10.5, C["gray"], "middle")

w('</svg>')

svg = out.getvalue()
with open(r"D:\study\无人机\图表\图1_作业型无人机发展与分类框架.svg", "w", encoding="utf-8") as f:
    f.write(svg)
print("svg ok", len(svg))
