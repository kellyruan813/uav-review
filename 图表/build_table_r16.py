# -*- coding: utf-8 -*-
"""
COMPAG-style three-line (booktabs) comparison table for 16 reviews.
Outputs: PNG (600 dpi) + PDF (vector) + SVG.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
matplotlib.rcParams["pdf.fonttype"] = 42
matplotlib.rcParams["ps.fonttype"] = 42

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE = "Table_review_matrix_R16"

# ---------------------------------------------------------------- data
HEADERS = ["ID", "Review", "Review scope",
           "Tasks", "Mechanisms", "Configuration", "Modeling", "Control",
           u"Platform\u2013\nmechanism"]

ROWS = [
    ("R01", "Yao et al. (2025)",       "General UAV payload review",                 "Y", "Y", "P", "N", "Y", "P"),
    ("R02", "Meng et al. (2020)",      "General aerial manipulation review",         "P", "Y", "Y", "Y", "Y", "Y"),
    ("R03", "Zhang et al. (2026)",     "General aerial physical interaction review", "P", "Y", "Y", "P", "Y", "Y"),
    ("R04", "Delavarpour et al. (2023)", "Agricultural UAV spraying review",         "Y", "Y", "P", "N", "P", "N"),
    ("R05", "Gatkal et al. (2025)",    "Agricultural UAV spraying review",           "Y", "P", "P", "N", "N", "P"),
    ("R06", "Zhang S. et al. (2026)",  "Agricultural UAV variable-rate spraying review", "Y", "Y", "P", "N", "Y", "P"),
    ("R07", "Sapkota et al. (2026)",   "Agricultural robotic pollination review",    "Y", "Y", "N", "N", "N", "P"),
    ("R08", "Guebsi et al. (2024)",    "Agricultural UAV review",                    "Y", "Y", "N", "N", "P", "N"),
    ("R09", "del Cerro et al. (2021)", "Agricultural UAV review",                    "Y", "P", "N", "N", "N", "P"),
    ("R10", "Kim et al. (2019)",       "Agricultural UAV review",                    "Y", "P", "N", "N", "N", "P"),
    ("R11", "Arsenoaia et al. (2026)", "Agricultural UAV review",                    "Y", "P", "N", "N", "N", "P"),
    ("R12", "Yu et al. (2022)",        "Agricultural UAV review",                    "Y", "N", "N", "N", "N", "P"),
    ("R13", "Nahiyoon et al. (2024)",  "Agricultural UAV review",                    "Y", "Y", "N", "N", "N", "P"),
    ("R14", "Hu et al. (2022)",        "Agricultural UAV review",                    "Y", "Y", "P", "N", "Y", "P"),
    ("R15", "Wang et al. (2026)",      "Agricultural ground-equipment review",       "Y", "Y", "P", "N", "Y", "N"),
    ("R16", "Jo et al. (2025)",        "Agricultural ground-robot review",           "Y", "Y", "Y", "Y", "Y", "P"),
]

SYM = {"Y": u"\u2713", "P": u"\u25B3", "N": u"\u2014"}

FOOT_PARTS_RAW = [
    (u"\u2713", "sym"),
    (u" explicitly addressed;    ", "txt"),
    (u"\u25B3", "sym"),
    (u" partially addressed;    ", "txt"),
    (u"\u2014 not addressed.", "txt"),
]

# ---------------------------------------------------------------- fonts
SERIF = FontProperties(family=["Times New Roman", "DejaVu Serif"])
SYMB = FontProperties(family=["DejaVu Sans"])

FOOT_PARTS = [(s, SYMB if k == "sym" else SERIF, 7.2) for s, k in FOOT_PARTS_RAW]

FS = 8.0        # body point size
FS_SYM = 7.6
FS_NOTE = 7.2
FS_HDR = 8.0

# ---------------------------------------------------------------- geometry (inch)
COL_W = [0.42, 1.26, 2.30, 0.44, 0.62, 0.70, 0.52, 0.44, 0.60]
W = sum(COL_W)

PAD = 0.035                     # left inset for text cells
ROW_H = 0.195
HDR_H = 0.305

Y_TOP = 0.150
Y_HDR_BOT = Y_TOP + HDR_H
Y_DATA0 = Y_HDR_BOT + 0.080
Y_DATA_END = Y_DATA0 + ROW_H * len(ROWS)
Y_BOT = Y_DATA_END + 0.070
Y_NOTE = Y_BOT + 0.175
H = Y_NOTE + 0.105

LW_TOP = 1.35
LW_HDR = 0.75
LW_BOT = 1.35


def build():
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")

    xs = [0.0]
    for w in COL_W:
        xs.append(xs[-1] + w)

    # ---- rules
    ax.plot([0, W], [Y_TOP, Y_TOP], color="black", lw=LW_TOP, solid_capstyle="butt")
    ax.plot([0, W], [Y_HDR_BOT, Y_HDR_BOT], color="black", lw=LW_HDR, solid_capstyle="butt")
    ax.plot([0, W], [Y_BOT, Y_BOT], color="black", lw=LW_BOT, solid_capstyle="butt")

    # ---- header
    yc = (Y_TOP + Y_HDR_BOT) / 2.0
    for j, h in enumerate(HEADERS):
        if 1 <= j <= 2:
            ax.text(xs[j] + PAD, yc, h, fontproperties=SERIF, fontsize=FS_HDR,
                    ha="left", va="center", color="black")
        else:
            ax.text(xs[j] + COL_W[j] / 2.0, yc, h, fontproperties=SERIF,
                    fontsize=FS_HDR, ha="center", va="center",
                    color="black", linespacing=1.15)

    # ---- body
    for i, row in enumerate(ROWS):
        yc = Y_DATA0 + ROW_H * i + ROW_H / 2.0
        # ID
        ax.text(xs[0] + COL_W[0] / 2.0, yc, row[0], fontproperties=SERIF,
                fontsize=FS, ha="center", va="center", color="black")
        # Review / scope
        ax.text(xs[1] + PAD, yc, row[1], fontproperties=SERIF, fontsize=FS,
                ha="left", va="center", color="black")
        ax.text(xs[2] + PAD, yc, row[2], fontproperties=SERIF, fontsize=FS,
                ha="left", va="center", color="black")
        # marks
        for k in range(6):
            j = 3 + k
            ax.text(xs[j] + COL_W[j] / 2.0, yc, SYM[row[3 + k]],
                    fontproperties=SYMB, fontsize=FS_SYM,
                    ha="center", va="center", color="black")

    # ---- footnote (rich line: serif words + sans symbols)
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    xf = 0.0
    for txt, fp, fs in FOOT_PARTS:
        t = ax.text(xf, Y_NOTE, txt, fontproperties=fp, fontsize=fs,
                    ha="left", va="center", color="black")
        bb = t.get_window_extent(rend)
        xf += bb.width / fig.dpi

    for ext, kw in (("png", dict(dpi=600)),
                    ("pdf", {}),
                    ("svg", {})):
        p = os.path.join(OUT_DIR, BASE + "." + ext)
        fig.savefig(p, facecolor="white", **kw)
        print("wrote", p)
    plt.close(fig)


if __name__ == "__main__":
    build()
