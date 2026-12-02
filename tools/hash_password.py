# -*- coding: utf-8 -*-
"""Әкімші құпиясөзінің хэшін жасау. Нәтижені .env файлындағы ADMIN_PASSWORD_HASH жолына қойыңыз."""
import getpass
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from security import hash_password  # noqa: E402

if __name__ == "__main__":
    pw = sys.argv[1] if len(sys.argv) > 1 else getpass.getpass("Жаңа құпиясөз: ")
    if len(pw) < 8:
        sys.exit("Құпиясөз кемінде 8 таңбадан тұруы керек.")
    print("ADMIN_PASSWORD_HASH='" + hash_password(pw) + "'")
