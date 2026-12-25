"""Offline audit of ordered agent consent events."""
import json
import sys


def audit(lines):
    pending, seen = set(), set()
    count = 0
    for count, line in enumerate(lines, 1):
        try:
            row = json.loads(line)
        except ValueError:
            return count, "invalid JSON"
        fields = ("run", "request", "action", "target", "event")
        if (not isinstance(row, dict) or set(row) != set(fields)
                or any(not isinstance(v, str) or not v.strip() for v in row.values())):
            return count, "invalid schema"
        key = tuple(row[k] for k in fields[:4])
        if row["event"] == "approve":
            if key[:2] in seen:
                return count, "reused request"
            seen.add(key[:2])
            pending.add(key)
        elif row["event"] in ("execute", "revoke"):
            if key not in pending:
                return count, "no matching active approval"
            pending.remove(key)
        else:
            return count, "unknown event"
    return (count, "pass") if count else (0, "empty trace")


if __name__ == "__main__":
    number, result = audit(sys.stdin)
    print(json.dumps({"line": number, "result": result}))
    sys.exit(int(result != "pass"))
