# -*- coding: utf-8 -*-
"""导出 PDF 预览：Excel 表 + Word 卡片"""
import os, sys
from comtypes.client import CreateObject

BASE = r"D:\study\无人机\农业作业类型文献_2026-11-30"

def excel_pdf(src, dst):
    app = CreateObject("Excel.Application", dynamic=True)
    app.Visible = False
    app.DisplayAlerts = False
    wb = app.Workbooks.Open(src)
    wb.ExportAsFixedFormat(0, dst)
    wb.Close(False)
    app.Quit()

def word_pdf(src, dst):
    app = CreateObject("Word.Application", dynamic=True)
    app.Visible = False
    doc = app.Documents.Open(src, ReadOnly=True)
    doc.ExportAsFixedFormat(dst, 17)
    doc.Close(False)
    app.Quit()

if __name__ == "__main__":
    excel_pdf(os.path.join(BASE, "农业作业型无人机_执行机制重分类精读表_2026-12-02.xlsx"),
              os.path.join(BASE, "_pv_v3_table.pdf"))
    word_pdf(os.path.join(BASE, "农业作业型无人机_执行机制重分类精读表_2026-12-02.docx"),
             os.path.join(BASE, "_pv_v3_doc.pdf"))
    print("done")
