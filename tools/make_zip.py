# -*- coding: utf-8 -*-
"""
Жобаны ZIP архивіне жинау.
Қолдану:  python tools/make_zip.py            (деректер базасынсыз)
          python tools/make_zip.py --with-db  (SQLite базасымен бірге)
.env (құпия кілттер), __pycache__ және уақытша файлдар архивке ЕНБЕЙДІ.
"""
from __future__ import annotations

import io
import sys
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXCLUDE_DIRS = {"__pycache__", ".git", ".venv", "venv", ".pytest_cache", "dist"}
EXCLUDE_FILES = {".env"}


def build_zip(include_db: bool = False) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(ROOT.rglob("*")):
            rel = p.relative_to(ROOT)
            if any(part in EXCLUDE_DIRS for part in rel.parts) or p.is_dir():
                continue
            if p.name in EXCLUDE_FILES or p.suffix in (".pyc", ".zip"):
                continue
            if p.suffix in (".db", ".db-journal") and not include_db:
                continue
            if "generated" in rel.parts:  # иллюстрациялар іске қосқанда қайта жасалады
                continue
            z.write(p, Path("ArcheoData") / rel)
    return buf.getvalue()


if __name__ == "__main__":
    data = build_zip("--with-db" in sys.argv)
    out = ROOT / "dist" / f"ArcheoData_{datetime.now():%Y%m%d_%H%M}.zip"
    out.parent.mkdir(exist_ok=True)
    out.write_bytes(data)
    print(f"✅ {out} ({len(data) / 1024:.0f} KB)")
