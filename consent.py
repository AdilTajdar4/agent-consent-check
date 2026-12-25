"""Offline audit of ordered agent consent events."""
import argparse
import json
import sys

__version__ = "0.1.0"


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


def main(argv=None):
    parser = argparse.ArgumentParser(prog="agent-consent-check", description=__doc__)
    parser.add_argument("trace", nargs="?", help="UTF-8 JSONL file (default: stdin)")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = parser.parse_args(argv)

    try:
        if args.trace is None:
            number, result = audit(sys.stdin)
        else:
            with open(args.trace, encoding="utf-8") as trace:
                number, result = audit(trace)
                # Validate the remaining bytes even if audit stopped early.
                while trace.read(65536):
                    pass
    except UnicodeDecodeError:
        print("Trace is not valid UTF-8", file=sys.stderr)
        return 2
    except OSError:
        print("Cannot read trace", file=sys.stderr)
        return 2

    print(json.dumps({"line": number, "result": result}))
    return int(result != "pass")


if __name__ == "__main__":
    sys.exit(main())
