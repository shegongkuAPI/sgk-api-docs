#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_links.py — 校验所有 md 内的相对链接与图片是否指向存在的文件。"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
bad: list[str] = []
checked = 0

for md in ROOT.rglob("*.md"):
    text = md.read_text(encoding="utf-8")
    for raw in LINK.findall(text):
        target = raw.strip().split(" ")[0].strip("<>")
        if not target or target.startswith(("http://", "https://", "mailto:", "#", "tel:")):
            continue
        path = target.split("#")[0]
        if not path:
            continue
        dest = (md.parent / unquote(path)).resolve()
        checked += 1
        if not dest.exists():
            bad.append(f"{md.relative_to(ROOT)} -> {target}")

print(f"links checked={checked} broken={len(bad)}")
for b in bad[:40]:
    print("  BROKEN", b)
sys.exit(1 if bad else 0)
