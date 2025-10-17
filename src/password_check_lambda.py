import json
import re
from typing import Dict, List, Any

COMMON_PASSWORDS = {
    "password", "password1", "password123", "123456", "12345678",
    "qwerty", "letmein", "welcome",
}

SPECIALS_RE = re.compile(r"[!@#$%^&*(),.?\":{}|<>]")
LOWER_RE = re.compile(r"[a-z]")
UPPER_RE = re.compile(r"[A-Z]")
DIGIT_RE = re.compile(r"\d")

def check_password_strength(pw: str) -> Dict[str, Any]:
    reasons: List[str] = []
    if pw is None:
        return {"ok": False, "reasons": ["missing_password"]}

    if len(pw) < 8:
        reasons.append("too_short")
    if not LOWER_RE.search(pw):
        reasons.append("no_lowercase")
    if not UPPER_RE.search(pw):
        reasons.append("no_uppercase")
    if not DIGIT_RE.search(pw):
        reasons.append("no_number")
    if not SPECIALS_RE.search(pw):
        reasons.append("no_special")
    if pw.lower() in COMMON_PASSWORDS:
        reasons.append("too_common")

    return {"ok": len(reasons) == 0, "reasons": reasons}

def handler(event, context=None):
    try:
        body = event
        if isinstance(event, dict) and "body" in event:
            raw = event.get("body")
            body = json.loads(raw) if isinstance(raw, str) else (raw or {})
        password = body.get("password") if isinstance(body, dict) else None
        result = check_password_strength(password)
        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps(result),
        }
    except Exception as e:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"ok": False, "reasons": ["invalid_payload"], "error": str(e)}),
        }

if __name__ == "__main__":
    import sys
    pw = sys.argv[1] if len(sys.argv) > 1 else None
    if not pw:
        print("Usage: python password_check_lambda.py <password>")
        raise SystemExit(2)
    print(json.dumps(check_password_strength(pw)))