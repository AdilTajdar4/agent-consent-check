# Agent Consent Check

Fail CI when an agent executes an action without a matching, single-use approval. Runs offline with Python 3.10+ and prints only a line number and verdict.

```sh
python3 -m unittest -v
python3 consent.py < trace.jsonl
```

Export one JSON object per line in chronological order. Supply exactly five nonempty strings. Use opaque identifiers and omit personal data and prompt text.

| Field | Meaning |
|---|---|
| run | Execution scope |
| request | Unique within run, including after consumption |
| action | Operation identifier |
| target | Immutable identifier binding the full operation parameters |
| event | approve, execute or revoke |

```mermaid
flowchart LR
  A[Ordered JSONL] --> B[Validate fields]
  B --> C{Event}
  C -->|approve| D[Register unused request]
  C -->|execute or revoke| E[Consume matching approval]
  D --> F[Pending approvals]
  F --> E
  E --> G[CI verdict]
```

Exit 1 on the first violation or empty input. Pending approvals at EOF are allowed. Memory grows with unique requests. Use trusted, complete traces with unique JSON keys. This checks ordering and binding only. It cannot authenticate approvers, detect omitted events or prevent live actions.
