import hashlib
import hmac
import os
import secrets
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
SECRET_FILE = ROOT / "data" / ".session_secret"


def _load_secret() -> bytes:
    configured_secret = os.getenv("SESSION_SECRET")
    if configured_secret:
        secret = configured_secret.encode("utf-8")
    else:
        SECRET_FILE.parent.mkdir(parents=True, exist_ok=True)
        try:
            with SECRET_FILE.open("x", encoding="ascii") as secret_file:
                configured_secret = secrets.token_urlsafe(48)
                secret_file.write(configured_secret)
            os.chmod(SECRET_FILE, 0o600)
        except FileExistsError:
            configured_secret = SECRET_FILE.read_text(encoding="ascii").strip()
        secret = configured_secret.encode("ascii")

    if len(secret) < 32:
        raise RuntimeError("SESSION_SECRET must contain at least 32 characters.")
    return secret


SESSION_SECRET = _load_secret()


def sign_owner_id(owner_id: str) -> str:
    signature = hmac.new(SESSION_SECRET, owner_id.encode("ascii"), hashlib.sha256).hexdigest()
    return f"{owner_id}.{signature}"


def verify_owner_cookie(cookie: str | None) -> str | None:
    if not cookie:
        return None

    owner_id, separator, supplied_signature = cookie.partition(".")
    if not separator or len(owner_id) != 32 or any(char not in "0123456789abcdef" for char in owner_id):
        return None

    expected_signature = hmac.new(SESSION_SECRET, owner_id.encode("ascii"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(supplied_signature, expected_signature):
        return None
    return owner_id
