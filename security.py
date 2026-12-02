# -*- coding: utf-8 -*-
"""
Әкімші авторизациясы: PBKDF2-SHA256 хэш, тұрақты уақытта салыстыру.
Хэш жасау:  python tools/hash_password.py
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import os
import secrets

ITERATIONS = 260_000


def hash_password(password: str, salt: bytes | None = None, iterations: int = ITERATIONS) -> str:
    salt = salt or secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, iterations)
    return f"pbkdf2_sha256${iterations}${base64.b64encode(salt).decode()}${base64.b64encode(dk).decode()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algo, it, salt_b64, hash_b64 = stored.split("$")
        if algo != "pbkdf2_sha256":
            return False
        dk = hashlib.pbkdf2_hmac("sha256", password.encode(), base64.b64decode(salt_b64), int(it))
        return hmac.compare_digest(dk, base64.b64decode(hash_b64))
    except (ValueError, TypeError):
        return False


def admin_configured() -> bool:
    return bool(os.getenv("ADMIN_PASSWORD_HASH") or os.getenv("ADMIN_PASSWORD"))


def check_credentials(username: str, password: str) -> bool:
    exp_user = os.getenv("ADMIN_USERNAME", "admin")
    user_ok = hmac.compare_digest(username.encode(), exp_user.encode())
    h = os.getenv("ADMIN_PASSWORD_HASH")
    if h:
        pw_ok = verify_password(password, h)
    else:
        plain = os.getenv("ADMIN_PASSWORD", "")
        pw_ok = bool(plain) and hmac.compare_digest(password.encode(), plain.encode())
    return user_ok and pw_ok
