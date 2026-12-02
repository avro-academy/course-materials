"""A signed, chained log of every action the agent takes, so nobody can quietly edit or delete a line.

Each receipt holds the tool call, its result, the hash of the receipt before it, and a signature
made with a secret key (HMAC-SHA256). Change any receipt, or remove one, and verify() finds it.
"""
import hashlib
import hmac
import json
import secrets
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import brightside  # noqa: E402

LOG = brightside.STATE / "receipts.jsonl"
KEY_FILE = brightside.STATE / "receipt.key"  # keep this secret, away from the agent


def _key():
    brightside.STATE.mkdir(exist_ok=True)
    if not KEY_FILE.exists():
        KEY_FILE.write_text(secrets.token_hex(32))
    return bytes.fromhex(KEY_FILE.read_text().strip())


def _canonical(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def _read():
    if not LOG.exists():
        return []
    return [json.loads(line) for line in LOG.read_text(encoding="utf-8").splitlines() if line.strip()]


def add(tool, args, result, approved_by=None):
    """Append one signed receipt for a tool call."""
    receipts = _read()
    body = {"n": len(receipts) + 1, "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "tool": tool, "args": args, "result": result, "approved_by": approved_by,
            "prev": receipts[-1]["hash"] if receipts else "start"}
    body["hash"] = hashlib.sha256(_canonical(body)).hexdigest()
    body["sig"] = hmac.new(_key(), body["hash"].encode(), "sha256").hexdigest()
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(body, ensure_ascii=False) + "\n")
    return body


def verify():
    """Check every receipt: its hash, its signature, and its link to the one before."""
    prev, problems = "start", []
    receipts = _read()
    for r in receipts:
        body = {k: v for k, v in r.items() if k not in ("hash", "sig")}
        if hashlib.sha256(_canonical(body)).hexdigest() != r["hash"]:
            problems.append(f"receipt {r['n']}: contents changed after signing")
        if not hmac.compare_digest(hmac.new(_key(), r["hash"].encode(), "sha256").hexdigest(), r["sig"]):
            problems.append(f"receipt {r['n']}: signature doesn't match")
        if r["prev"] != prev:
            problems.append(f"receipt {r['n']}: chain broken (a receipt before it was removed or changed)")
        prev = r["hash"]
    return len(receipts), problems


if __name__ == "__main__":
    count, problems = verify()
    print(f"{count} receipts checked: " + ("all good" if not problems else "PROBLEMS\n- " + "\n- ".join(problems)))
