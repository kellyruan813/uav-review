# -*- coding: utf-8 -*-
"""
Render Table_1_COMPAG_style.xlsx as a COMPAG (Elsevier) three-line table image.
Faithful to the workbook's content, hierarchy and three-rule layout.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
matplotlib.rcParams["pdf.fonttype"] = 42
matplotlib.rcParams["ps.fonttype"] = 42

OUT_DIR = r"C:\Users\30394\Desktop\汇报\阮子真\Table_1_COMPAG_style-chatgpt"
BASE = "Table_1_COMPAG_style_render"

TITLE = ("Table 1. Comparison of existing reviews on agricultural operation "
         "mechanisms and related technologies")

HEADERS = [("ID", "c"), ("Review", "l"), ("Review scope", "l"),
           ("Tasks", "c"), ("Mechanisms", "c"), ("Configuration", "c"),
           ("Modeling", "c"), ("Control", "c"), (u"Platform\u2013\nmechanism", "c")]

ROWS = [
    ("R01", "Yao et al. (2025)",          "General UAV payload review",                 "Y", "Y", "P", "N", "Y", "P"),
    ("R02", "Meng et al. (2020)",         "General aerial manipulation review",         "P", "Y", "Y", "Y", "Y", "Y"),
    ("R03", "Zhang et al. (2026)",        "General aerial physical interaction review", "P", "Y", "Y", "P", "Y", "Y"),
    ("R04", "Delavarpour et al. (2023)",  "Agricultural UAV spraying review",           "Y", "Y", "P", "N", "P", "N"),
    ("R05", "Gatkal et al. (2025)",       "Agricultural UAV spraying review",           "Y", "P", "P", "N", "N", "P"),
    ("R06", "Zhang S. et al. (2026)",     "Agricultural UAV variable-rate spraying review", "Y", "Y", "P", "N", "Y", "P"),
    ("R07", "Sapkota et al. (2026)",      "Agricultural robotic pollination review",    "Y", "Y", "N", "N", "N", "P"),
    ("R08", "Guebsi et al. (2024)",       "Agricultural UAV review",                    "Y", "Y", "N", "N", "P", "N"),
    ("R09", "del Cerro et al. (2021)",    "Agricultural UAV review",                    "Y", "P", "N", "N", "N", "P"),
    ("R10", "Kim et al. (2019)",          "Agricultural UAV review",                    "Y", "P", "N", "N", "N", "P"),
    ("R11", "Arsenoaia et al. (2026)",    "Agricultural UAV review",                    "Y", "P", "N", "N", "N", "P"),
    ("R12", "Yu et al. (2022)",           "Agricultural UAV review",                    "Y", "N", "N", "N", "N", "P"),
    ("R13", "Nahiyoon et al. (2024)",     "Agricultural UAV review",                    "Y", "Y", "N", "N", "N", "P"),
    ("R14", "Hu et al. (2022)",           "Agricultural UAV review",                    "Y", "Y", "P", "N", "Y", "P"),
    ("R15", "Wang et al. (2026)",         "Agricultural ground-equipment review",       "Y", "Y", "P", "N", "Y", "N"),
    ("R16", "Jo et al. (2025)",           "Agricultural ground-robot review",           "Y", "Y", "Y", "Y", "Y", "P"),
]

NOTES = (u"Notes: \u2713 indicates substantial coverage of the corresponding topic; "
         u"\u25B3 indicates partial or limited coverage; \u2014 indicates that no substantive "
         u"coverage was identified in the reviewed article. Configuration design and mechanical "
         u"modeling refer specifically to operation mechanisms rather than UAV platform "
         u"configurations or general process models. Intelligent control refers to control "
         u"strategies associated with operation mechanisms, rather than flight control alone. "
         u"Reviews focusing on ground-based agricultural equipment or robots are identified by "
         u"their review scope and should not be interpreted as direct evidence of UAV-based "
         u"operation mechanisms.")

SYM = {"Y": u"\u2713", "P": u"\u25B3", "N": u"\u2014"}
SYMCH = set(u"\u2713\u25B3")

# ---------------------------------------------------------------- fonts / sizes
SERIF = FontProperties(family=["Times New Roman"])
SERIF_B = FontProperties(family=["Times New Roman"], weight="bold")
SYMB = FontProperties(family=["DejaVu Sans"])

FS_TITLE = 9.5
FS_HDR = 8.0
FS = 8.0
FS_SYM = 7.6
FS_NOTE = 7.2

# ---------------------------------------------------------------- geometry (inch)
COL_W = [0.40, 1.26, 2.28, 0.34, 0.66, 0.75, 0.51, 0.44, 0.61]
W = sum(COL_W)
PAD = 0.030

ROW_H = 0.186
HDR_LH = 0.132
TITLE_LH = 0.175
NOTE_LH = 0.122

LW_TOP = 1.35
LW_MID = 0.75
LW_BOT = 1.35


def build():
    fig = plt.figure(figsize=(W, 6.0), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(6.0, 0)
    ax.axis("off")
    fig.canvas.draw()
    rd = fig.canvas.get_renderer()
    DPI = fig.dpi

    def _raw(s, fp, fs):
        t = ax.text(0, 0, s, fontproperties=fp, fontsize=fs)
        b = t.get_window_extent(rd)
        t.remove()
        return b.width / DPI

    def space_w(fs):
        # width of one space, obtained by difference (trailing spaces are stripped)
        return _raw("x x", SERIF, fs) - _raw("xx", SERIF, fs)

    def tw(s, fp, fs):
        body = s.rstrip()
        if s == "":
            return 0.0
        if body == "":
            return space_w(fs) * len(s)
        w = _raw(body, fp, fs)
        if body != s:
            w += (len(s) - len(body)) * space_w(fs)
        return w

    def toks(s):
        out, buf = [], u""
        for ch in s:
            if ch in SYMCH:
                if buf:
                    out.append((buf, SERIF))
                    buf = u""
                out.append((ch, SYMB))
            else:
                buf += ch
        if buf:
            out.append((buf, SERIF))
        return out

    def measure_runs(runs, fs):
        return sum(tw(s, fp, fs) for s, fp in runs)

    def measure_str(s, fs):
        return measure_runs(toks(s), fs)

    def wrap(s, maxw, fs):
        lines, cur = [], u""
        for word in s.split(u" "):
            trial = (cur + u" " + word) if cur else word
            if cur and measure_str(trial, fs) > maxw:
                lines.append(cur)
                cur = word
            else:
                cur = trial
        if cur:
            lines.append(cur)
        return lines

    def draw_runs(runs, x, y, fs):
        for s, fp in runs:
            ax.text(x, y, s, fontproperties=fp, fontsize=fs,
                    ha="left", va="center", color="black")
            x += tw(s, fp, fs)

    # ---- pre-measure flexible blocks
    note_lines = wrap(NOTES, W - 0.020, FS_NOTE)

    y_title = 0.115
    y_after_title = y_title + TITLE_LH * 1.0 + 0.075
    y_hdr_top = y_after_title
    hdr_2line = 1 if len(HEADERS[8][0].split("\n")) > 1 else 0
    hdr_h = HDR_LH * (1 + hdr_2line) + 0.075
    y_hdr_bot = y_hdr_top + hdr_h
    y_data0 = y_hdr_bot + 0.070
    y_data_end = y_data0 + ROW_H * len(ROWS)
    y_bot = y_data_end + 0.060
    y_note = y_bot + 0.155
    H = y_note + NOTE_LH * len(note_lines) + 0.075

    fig.set_size_inches(W, H)
    ax.set_ylim(H, 0)
    fig.canvas.draw()
    rd = fig.canvas.get_renderer()

    # ---- title
    ax.text(0, y_title + TITLE_LH * 0.45, TITLE, fontproperties=SERIF_B,
            fontsize=FS_TITLE, ha="left", va="center", color="black")

    # ---- rules
    ax.plot([0, W], [y_hdr_top, y_hdr_top], color="black", lw=LW_TOP, solid_capstyle="butt")
    ax.plot([0, W], [y_hdr_bot, y_hdr_bot], color="black", lw=LW_MID, solid_capstyle="butt")
    ax.plot([0, W], [y_bot, y_bot], color="black", lw=LW_BOT, solid_capstyle="butt")

    xs = [0.0]
    for w in COL_W:
        xs.append(xs[-1] + w)

    # ---- header (vertically centred in band, multi-line supported)
    hdr_lines = [h.split("\n") for h, a in HEADERS]
    band_mid = (y_hdr_top + y_hdr_bot) / 2.0
    for j, lines in enumerate(hdr_lines):
        n = len(lines)
        for k, ln in enumerate(lines):
            yy = band_mid + (k - (n - 1) / 2.0) * HDR_LH
            if HEADERS[j][1] == "c":
                ax.text(xs[j] + COL_W[j] / 2.0, yy, ln, fontproperties=SERIF_B,
                        fontsize=FS_HDR, ha="center", va="center", color="black")
            else:
                ax.text(xs[j] + PAD, yy, ln, fontproperties=SERIF_B,
                        fontsize=FS_HDR, ha="left", va="center", color="black")

    # ---- body
    for i, row in enumerate(ROWS):
        yc = y_data0 + ROW_H * i + ROW_H / 2.0
        ax.text(xs[0] + COL_W[0] / 2.0, yc, row[0], fontproperties=SERIF,
                fontsize=FS, ha="center", va="center", color="black")
        ax.text(xs[1] + PAD, yc, row[1], fontproperties=SERIF, fontsize=FS,
                ha="left", va="center", color="black")
        ax.text(xs[2] + PAD, yc, row[2], fontproperties=SERIF, fontsize=FS,
                ha="left", va="center", color="black")
        for k in range(6):
            j = 3 + k
            ax.text(xs[j] + COL_W[j] / 2.0, yc, SYM[row[3 + k]],
                    fontproperties=SYMB, fontsize=FS_SYM,
                    ha="center", va="center", color="black")

    # ---- notes (rich runs, wrapped, left aligned)
    for k, line in enumerate(note_lines):
        draw_runs(toks(line), 0.0, y_note + NOTE_LH * (k + 0.5), FS_NOTE)

    for ext, kw in (("png", dict(dpi=600)), ("pdf", {})):
        p = os.path.join(OUT_DIR, BASE + "." + ext)
        fig.savefig(p, facecolor="white", **kw)
        print("wrote", p, "| size in = %.3f x %.3f (%.1f x %.1f mm)"
              % (W, H, W * 25.4, H * 25.4))
    plt.close(fig)


if __name__ == "__main__":
    build()
