import subprocess
import sys
import tempfile
import unittest

from test_consent import event


def run_cli(*args, stdin=""):
    process = subprocess.run(
        [sys.executable, "consent.py", *args],
        input=stdin, capture_output=True, encoding="utf-8",
    )
    return process.returncode, process.stdout, process.stderr


class CliTests(unittest.TestCase):
    def test_stdin(self):
        self.assertEqual(run_cli(stdin=event("approve")),
                         (0, '{"line": 1, "result": "pass"}\n', ""))
        self.assertEqual(run_cli(stdin="{"),
                         (1, '{"line": 1, "result": "invalid JSON"}\n', ""))

    def test_file(self):
        with tempfile.NamedTemporaryFile(dir=".") as trace:
            trace.write(event("approve").encode())
            trace.flush()
            self.assertEqual(run_cli(trace.name),
                             (0, '{"line": 1, "result": "pass"}\n', ""))

    def test_file_errors(self):
        with tempfile.NamedTemporaryFile(dir=".") as trace:
            trace.write(b"\xff")
            trace.flush()
            for path in (trace.name, trace.name + ".missing"):
                with self.subTest(path=path):
                    code, output, error = run_cli(path)
                    self.assertEqual((code, output), (2, ""))
                    self.assertRegex(error, r"^[^\n]+\n$")

    def test_version(self):
        self.assertEqual(run_cli("--version"), (0, "agent-consent-check 0.1.0\n", ""))
