# -*- coding: utf-8 -*-
"""按数据模块生成分类工作簿：python build_cat.py seed fert ..."""
import importlib
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import catlib


def run(name):
    mod = importlib.import_module("data_" + name)
    cfg = dict(mod.CFG)
    cfg["out"] = os.path.join(BASE, cfg["out"])
    catlib.build(cfg)


if __name__ == "__main__":
    names = sys.argv[1:] or ["seed", "fert"]
    for n in names:
        run(n)
