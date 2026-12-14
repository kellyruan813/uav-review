# -*- coding: utf-8 -*-
"""Export the same 16-review matrix as an Excel sheet formatted as a three-line table."""
import os
import importlib.util
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("bt", os.path.join(HERE, "build_table_r16.py"))
bt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bt)

wb = Workbook()
ws = wb.active
ws.title = "Review matrix"

FONT = "Times New Roman"
C = Font(name=FONT, size=10)
CB = Font(name=FONT, size=10, bold=True)

top = Side(style="medium")
mid = Side(style="thin")
none = Side(style="none")

COL_W = [6, 24, 42, 9, 12, 14, 10, 9, 17]

# header
hdr = ["ID", "Review", "Review scope", "Tasks", "Mechanisms",
       "Configuration", "Modeling", "Control", "Platform\u2013mechanism"]
for j, h in enumerate(hdr, start=1):
    c = ws.cell(row=1, column=j, value=h)
    c.font = CB
    c.alignment = Alignment(horizontal="center" if j == 1 or j >= 4 else "left",
                            vertical="center", wrap_text=(j == 9))
    c.border = Border(top=top, bottom=mid, left=none, right=none)

for i, row in enumerate(bt.ROWS, start=2):
    vals = [row[0], row[1], row[2]] + [bt.SYM[x] for x in row[3:]]
    last = (i == len(bt.ROWS) + 1)
    for j, v in enumerate(vals, start=1):
        c = ws.cell(row=i, column=j, value=v)
        c.font = C
        c.alignment = Alignment(horizontal="center" if j == 1 or j >= 4 else "left",
                                vertical="center")
        c.border = Border(top=none, bottom=top if last else none, left=none, right=none)

note_row = len(bt.ROWS) + 3
ws.cell(row=note_row, column=1,
        value=u"\u2713 explicitly addressed;   \u25B3 partially addressed;   \u2014 not addressed."
        ).font = Font(name=FONT, size=9, italic=False)

for j, w in enumerate(COL_W, start=1):
    ws.column_dimensions[get_column_letter(j)].width = w

ws.row_dimensions[1].height = 30
for i in range(2, len(bt.ROWS) + 2):
    ws.row_dimensions[i].height = 16

ws.print_options.horizontalCentered = True
ws.page_setup.orientation = "landscape"
ws.page_setup.fitToWidth = 1
ws.page_setup.fitToHeight = 0
ws.sheet_properties.pageSetUpPr.fitToPage = True
ws.print_area = f"A1:I{note_row}"

out = os.path.join(HERE, bt.BASE + ".xlsx")
wb.save(out)
print("wrote", out)
