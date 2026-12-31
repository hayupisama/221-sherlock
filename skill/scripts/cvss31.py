#!/usr/bin/env python3
"""CVSS 3.1 base score calculator.

Implements the formulas of the FIRST CVSS v3.1 specification (section 7 and
Appendix A). Standard library only. Deterministic: the same vector always
gives the same score.

Usage:
    python3 -I cvss31.py "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"

Output: one JSON object with the vector, the base score and the severity.
Exit code 0 on success. Exit code 2 when the vector is incomplete or invalid:
nothing is scored in that case.

Scope: the script computes a score from the vector it receives. It does not
check that the chosen metrics are right for the code under review. Only base
metrics are accepted; temporal and environmental metrics are refused.
"""

import json
import sys

PREFIX = "CVSS:3.1/"

# Allowed values for each base metric (FIRST CVSS v3.1, section 6.1).
ALLOWED = {
    "AV": ("N", "A", "L", "P"),
    "AC": ("L", "H"),
    "PR": ("N", "L", "H"),
    "UI": ("N", "R"),
    "S": ("U", "C"),
    "C": ("H", "L", "N"),
    "I": ("H", "L", "N"),
    "A": ("H", "L", "N"),
}
ORDER = ("AV", "AC", "PR", "UI", "S", "C", "I", "A")

# Metric weights (FIRST CVSS v3.1, section 7.4).
AV_WEIGHT = {"N": 0.85, "A": 0.62, "L": 0.55, "P": 0.2}
AC_WEIGHT = {"L": 0.77, "H": 0.44}
PR_WEIGHT_UNCHANGED = {"N": 0.85, "L": 0.62, "H": 0.27}
PR_WEIGHT_CHANGED = {"N": 0.85, "L": 0.68, "H": 0.5}
UI_WEIGHT = {"N": 0.85, "R": 0.62}
CIA_WEIGHT = {"H": 0.56, "L": 0.22, "N": 0.0}


class CvssError(ValueError):
    """Raised when a vector is incomplete or invalid."""


def parse_vector(vector):
    """Return a dict of metric -> value for a complete, valid base vector.

    Raises CvssError for anything else: wrong prefix, unknown or duplicate
    metric, invalid value, or missing base metric.
    """
    if not isinstance(vector, str):
        raise CvssError("the vector must be a string")
    if not vector.startswith(PREFIX):
        raise CvssError("the vector must start with 'CVSS:3.1/'")
    body = vector[len(PREFIX):]
    if not body:
        raise CvssError("no metric after the prefix")

    values = {}
    for part in body.split("/"):
        pieces = part.split(":")
        if len(pieces) != 2:
            raise CvssError("malformed metric: %r" % part)
        name, value = pieces
        if name not in ALLOWED:
            raise CvssError("unknown or non-base metric: %r" % name)
        if name in values:
            raise CvssError("duplicate metric: %s" % name)
        if value not in ALLOWED[name]:
            raise CvssError("invalid value for %s: %r" % (name, value))
        values[name] = value

    missing = [name for name in ORDER if name not in values]
    if missing:
        raise CvssError("missing metric(s): %s" % ", ".join(missing))
    return values


def roundup(value):
    """CVSS v3.1 Roundup (Appendix A): smallest number with one decimal that is >= value."""
    int_input = round(value * 100000)
    if int_input % 10000 == 0:
        return int_input / 100000.0
    return (int_input // 10000 + 1) / 10.0


def base_score(values):
    """Return the base score (0.0 to 10.0) for parsed base metrics."""
    changed = values["S"] == "C"

    iss = 1 - (
        (1 - CIA_WEIGHT[values["C"]])
        * (1 - CIA_WEIGHT[values["I"]])
        * (1 - CIA_WEIGHT[values["A"]])
    )
    if changed:
        impact = 7.52 * (iss - 0.029) - 3.25 * (iss - 0.02) ** 15
    else:
        impact = 6.42 * iss

    pr_weight = (PR_WEIGHT_CHANGED if changed else PR_WEIGHT_UNCHANGED)[values["PR"]]
    exploitability = (
        8.22
        * AV_WEIGHT[values["AV"]]
        * AC_WEIGHT[values["AC"]]
        * pr_weight
        * UI_WEIGHT[values["UI"]]
    )

    if impact <= 0:
        return 0.0
    if changed:
        return roundup(min(1.08 * (impact + exploitability), 10))
    return roundup(min(impact + exploitability, 10))


def severity(score):
    """Qualitative rating of a base score (FIRST CVSS v3.1, section 5)."""
    if score == 0:
        return "None"
    if score < 4.0:
        return "Low"
    if score < 7.0:
        return "Medium"
    if score < 9.0:
        return "High"
    return "Critical"


def main(argv):
    if len(argv) != 2:
        sys.stderr.write("usage: cvss31.py 'CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H'\n")
        return 2
    vector = argv[1]
    try:
        values = parse_vector(vector)
    except CvssError as error:
        sys.stderr.write("invalid vector: %s\n" % error)
        return 2
    score = base_score(values)
    result = {"vector": vector, "base_score": score, "severity": severity(score)}
    sys.stdout.write(json.dumps(result) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
