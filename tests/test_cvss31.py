"""Tests for skill/scripts/cvss31.py.

Run from the repository root:
    python3 -m unittest discover -s tests -v

Provenance of the expected values. Keep these distinctions when documenting results:

- WIDELY_PUBLISHED: scores commonly published for these vectors. They were not
  run against the official FIRST calculator in this work.
- RECALCULATED: scores recalculated independently from the CVSS 3.1 formulas,
  weights, Roundup rule and severity bands, on 2026-12-31. They were NOT
  obtained from the official FIRST calculator, which requires JavaScript.
  This is a consistency check, not an official verification.
- Formulas, weights, Roundup and severity bands were checked against the text
  of the FIRST CVSS v3.1 specification (consulted 2026-12-30).

A vector confirmed on the official FIRST calculator moves to OFFICIAL, with its
date and the calculator reference.
"""

import io
import json
import os
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "skill", "scripts"))

import cvss31  # noqa: E402

# (vector, expected base score, expected severity)
WIDELY_PUBLISHED = [
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H", 9.8, "Critical"),
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N", 7.5, "High"),
    ("CVSS:3.1/AV:L/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H", 7.8, "High"),
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N", 6.1, "Medium"),
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H", 10.0, "Critical"),
    ("CVSS:3.1/AV:P/AC:H/PR:H/UI:R/S:U/C:L/I:N/A:N", 1.6, "Low"),
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:N", 0.0, "None"),
]

# Recalculated independently on 2026-12-31, covering every value of AV, AC,
# PR (both scopes), UI, a zero score, and a changed-scope case with low impact.
# Not obtained from the official FIRST calculator.
RECALCULATED = [
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H", 9.8, "Critical"),
    ("CVSS:3.1/AV:A/AC:L/PR:N/UI:N/S:U/C:L/I:L/A:N", 5.4, "Medium"),
    ("CVSS:3.1/AV:P/AC:H/PR:H/UI:R/S:U/C:L/I:N/A:N", 1.6, "Low"),
    ("CVSS:3.1/AV:L/AC:H/PR:L/UI:R/S:C/C:H/I:N/A:L", 6.1, "Medium"),
    ("CVSS:3.1/AV:N/AC:H/PR:L/UI:N/S:C/C:L/I:L/A:L", 6.0, "Medium"),
    ("CVSS:3.1/AV:N/AC:L/PR:H/UI:N/S:C/C:H/I:H/A:H", 9.1, "Critical"),
    ("CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:C/C:N/I:N/A:H", 7.7, "High"),
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:N/I:N/A:N", 0.0, "None"),
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H", 7.5, "High"),
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:U/C:H/I:N/A:N", 6.5, "Medium"),
    # Unrounded value is about 3.956, so Roundup must give 4.0 (Medium, not Low).
    ("CVSS:3.1/AV:L/AC:L/PR:H/UI:R/S:U/C:L/I:L/A:L", 4.0, "Medium"),
    ("CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:L/I:N/A:N", 5.8, "Medium"),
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


class WidelyPublishedScores(unittest.TestCase):
    def test_widely_published_vectors(self):
        for vector, expected_score, expected_severity in WIDELY_PUBLISHED:
            with self.subTest(vector=vector):
                score = cvss31.base_score(cvss31.parse_vector(vector))
                self.assertEqual(score, expected_score)
                self.assertEqual(cvss31.severity(score), expected_severity)


class RecalculatedScores(unittest.TestCase):
    def test_recalculated_vectors(self):
        for vector, expected_score, expected_severity in RECALCULATED:
            with self.subTest(vector=vector):
                score = cvss31.base_score(cvss31.parse_vector(vector))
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
        self.assertEqual(cvss31.roundup(3.956), 4.0)


class CommandLine(unittest.TestCase):
    def test_valid_vector_outputs_json_and_exit_zero(self):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = cvss31.main(["cvss31.py", WIDELY_PUBLISHED[0][0]])
        self.assertEqual(code, 0)
        result = json.loads(buffer.getvalue())
        self.assertEqual(result["base_score"], 9.8)
        self.assertEqual(result["severity"], "Critical")

    def test_invalid_vector_exits_two(self):
        buffer = io.StringIO()
        with redirect_stderr(buffer):
            code = cvss31.main(["cvss31.py", "CVSS:3.1/AV:N"])
        self.assertEqual(code, 2)
        self.assertIn("invalid vector", buffer.getvalue())


if __name__ == "__main__":
    unittest.main()
