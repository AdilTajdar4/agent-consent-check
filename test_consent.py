import json
import unittest
from consent import audit


def event(kind, **changes):
    row = dict(event=kind, run="r", request="q", action="write", target="t")
    return json.dumps(dict(row, **changes))


class TraceTests(unittest.TestCase):
    def test_interleaved(self):
        self.assertEqual(audit([event("approve"), event("approve", run="b"),
                                event("execute"), event("revoke", run="b")]), (4, "pass"))

    def test_binding(self):
        for field in ("run", "request", "action", "target"):
            with self.subTest(field=field):
                self.assertEqual(audit([event("approve"), event("execute", **{field:"x"})]),
                                 (2, "no matching active approval"))

    def test_single_use(self):
        for end in ("execute", "revoke"):
            prefix = [event("approve"), event(end)]
            self.assertEqual(audit(prefix + [event("execute")])[0], 3)
            self.assertEqual(audit(prefix + [event("execute")])[1], "no matching active approval")
            self.assertEqual(audit(prefix + [event("approve")])[1], "reused request")

    def test_fail_closed(self):
        for rows in ([], ["{"], ["null"], [event("skip")], [event("approve", run=" ")],
                     [event("execute")], [event("approve", extra=True)]):
            self.assertNotEqual(audit(rows)[1], "pass")
