"""Stand-in Authorization Server: mints and validates HS256 JWTs. Settings come from the environment.

    python util.py                    # admin token (Admin.Write + User.Read) -> token.txt
    python util.py --no-admin-scope   # token without Admin.Write            -> 403
    python util.py --expired          # expired token                        -> 401
"""
import argparse
import os
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError

load_dotenv()
PUBLIC_URL = os.getenv("PUBLIC_URL", "http://localhost:8080").rstrip("/")
SECRET_KEY = os.getenv("JWT_SECRET", "lab-only-secret-change-me-0123456789")  # HS256 needs 32+ bytes
ISSUER = os.getenv("ISSUER", "http://localhost:9000")
RESOURCE_URL = PUBLIC_URL + "/mcp"        # the server's PUBLIC address = the token audience


def generate_token(name="User Userson", scopes=("Admin.Write", "User.Read"), minutes=60):
    now = datetime.now(timezone.utc)
    payload = {"iss": ISSUER, "sub": "1234567890", "name": name, "aud": RESOURCE_URL,
               "client_id": "lab-client", "iat": now, "exp": now + timedelta(minutes=minutes),
               "scope": " ".join(scopes)}
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")


def validate_token(token: str) -> dict | None:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=["HS256"], audience=RESOURCE_URL, issuer=ISSUER)
    except ExpiredSignatureError:
        print("[FAIL] Token has expired.")
    except InvalidTokenError as e:
        print(f"[FAIL] Invalid token: {e}")
    return None


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-admin-scope", action="store_true")
    ap.add_argument("--expired", action="store_true")
    args = ap.parse_args()
    scopes = ("User.Read",) if args.no_admin_scope else ("Admin.Write", "User.Read")
    token = generate_token(scopes=scopes, minutes=-1 if args.expired else 60)
    with open("token.txt", "w") as f:
        f.write(token)
    print("Audience:", RESOURCE_URL)
    print("Wrote token.txt")
