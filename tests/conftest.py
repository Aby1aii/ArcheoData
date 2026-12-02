# Тесттер үшін уақытша деректер базасы және жобаның түбірін sys.path-қа қосу
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("ARCHEODATA_DB", str(Path(tempfile.mkdtemp()) / "test.db"))
os.environ["GROQ_API_KEY"] = ""          # тесттер демо-режимде, интернетсіз
os.environ["ADMIN_PASSWORD"] = "test-pass-123"
