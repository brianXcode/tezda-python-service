import json
import sys
from collections import Counter
from typing import Dict, Any, Iterable, Tuple

def anonymize(email: str) -> str:
    # first 3 chars + domain
    try:
        local, domain = email.split("@", 1)
        return f"{local[:3]}***@{domain}"
    except Exception:
        return email

def iter_logs(path: str) -> Iterable[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue

def is_registration(entry: Dict[str, Any]) -> bool:
    msg = json.dumps(entry).lower()
    return "user_registered" in msg or "register" in msg

def is_login_success(entry: Dict[str, Any]) -> Tuple[bool, str]:
    msg = json.dumps(entry).lower()
    success = "login_success" in msg
    email = entry.get("email") or entry.get("context", {}).get("email") or entry.get("email_hash")
    return success, email or ""

def is_login_failed(entry: Dict[str, Any]) -> Tuple[bool, str]:
    msg = json.dumps(entry).lower()
    failed = "login_failed" in msg or "invalid credentials" in msg
    email = entry.get("email") or entry.get("context", {}).get("email") or entry.get("email_hash")
    return failed, email or ""

def main():
    if len(sys.argv) < 2:
        print("Usage: python log_summarizer.py <logs.jsonl>")
        raise SystemExit(2)

    path = sys.argv[1]
    total_reg = 0
    total_login_success = 0
    total_login_fail = 0
    failed_counter: Counter = Counter()

    for entry in iter_logs(path):
        if is_registration(entry):
            total_reg += 1
        succ, _ = is_login_success(entry)
        if succ:
            total_login_success += 1
        fail, fail_email = is_login_failed(entry)
        if fail:
            total_login_fail += 1
            if fail_email:
                failed_counter[fail_email] += 1

    print("Summary")
    print(f"- total_registrations: {total_reg}")
    print(f"- total_login_successes: {total_login_success}")
    print(f"- total_login_failures: {total_login_fail}")

    print("- top_5_failure_emails:")
    for email, cnt in failed_counter.most_common(5):
        print(f"  - {anonymize(email)}: {cnt}")

if __name__ == "__main__":
    main()