"""Tests for skill/scripts/cvss31.py.

Run from the repository root:
    python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "skill", "scripts"))

import cvss31  # noqa: E402

# Reference vectors and scores from the FIRST CVSS v3.1 specification and its
# calculator. Each entry: (vector, expected base score, expected severity).
REFERENCE = [
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H", 9.8, "Critical"),
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N", 7.5, "High"),
    ("CVSS:3.1/AV:L/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H", 7.8, "High"),
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N", 6.1, "Medium"),
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H", 10.0, "Critical"),
    ("CVSS:3.1/AV:P/AC:H/PR:H/UI:R/S:U/C:L/I:N/A:N", 1.6, "Low"),
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:N", 0.0, "None"),
]

INVALID = [
    ("", "empty string"),
    ("AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H", "missing prefix"),
    ("CVSS:3.0/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H", "wrong version"),
    ("CVSS:3.1/", "no metric"),
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H", "missing A"),
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H/AV:N", "duplicate metric"),
    ("CVSS:3.1/AV:X/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H", "invalid value"),
    ("CVSS:3.1/av:n/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H", "lowercase value"),
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H/E:P", "temporal metric refused"),
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H/CR:H", "environmental metric refused"),
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:", "empty value"),
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H/", "trailing slash"),
    ("CVSS:3.1/AV-N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H", "malformed metric"),
]


class ReferenceScores(unittest.TestCase):
    def test_reference_vectors(self):
        for vector, expected_score, expected_severity in REFERENCE:
            with self.subTest(vector=vector):
                values = cvss31.parse_vector(vector)
                score = cvss31.base_score(values)
                self.assertEqual(score, expected_score)
                self.assertEqual(cvss31.severity(score), expected_severity)


class InvalidVectors(unittest.TestCase):
    def test_invalid_vectors_are_refused(self):
        for vector, reason in INVALID:
            with self.subTest(reason=reason):
                with self.assertRaises(cvss31.CvssError):
                    cvss31.parse_vector(vector)

    def test_non_string_refused(self):
        with self.assertRaises(cvss31.CvssError):
            cvss31.parse_vector(None)


class Roundup(unittest.TestCase):
    def test_roundup_rules(self):
        self.assertEqual(cvss31.roundup(4.02), 4.1)
        self.assertEqual(cvss31.roundup(4.0), 4.0)
        self.assertEqual(cvss31.roundup(9.8), 9.8)


class CommandLine(unittest.TestCase):
    def test_valid_vector_outputs_json_and_exit_zero(self):
        import io
        import json
        from contextlib import redirect_stdout

        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = cvss31.main(["cvss31.py", REFERENCE[0][0]])
        self.assertEqual(code, 0)
        result = json.loads(buffer.getvalue())
        self.assertEqual(result["base_score"], 9.8)
        self.assertEqual(result["severity"], "Critical")

    def test_invalid_vector_exits_two(self):
        import io
        from contextlib import redirect_stderr

        buffer = io.StringIO()
        with redirect_stderr(buffer):
            code = cvss31.main(["cvss31.py", "CVSS:3.1/AV:N"])
        self.assertEqual(code, 2)
        self.assertIn("invalid vector", buffer.getvalue())


if __name__ == "__main__":
    unittest.main()
