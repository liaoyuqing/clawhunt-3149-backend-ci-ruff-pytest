"""Coverage gate for the backend CI pipeline.

The gate reads the XML report produced by pytest-cov and fails the build when
the measured line coverage is below the COV_MIN threshold (default 80).
"""

from __future__ import annotations

import os
import sys
import xml.etree.ElementTree as ElementTree

DEFAULT_COV_MIN = 80.0
DEFAULT_REPORT = "coverage.xml"


def measured_line_rate(report_path: str) -> float:
    """Return the measured line coverage in percent from a Cobertura report."""
    tree = ElementTree.parse(report_path)
    root = tree.getroot()
    for element in root.iter("coverage"):
        rate = element.get("line-rate")
        if rate is not None:
            return float(rate) * 100.0
    raise SystemExit(f"the coverage report {report_path} has no line-rate attribute")


def main(argv: list[str]) -> int:
    """Run the gate and return the process exit code."""
    report_path = argv[1] if len(argv) > 1 else DEFAULT_REPORT
    threshold = float(os.environ.get("COV_MIN", DEFAULT_COV_MIN))
    measured = measured_line_rate(report_path)

    print(f"COV_MIN={threshold:.2f} measured={measured:.2f} report={report_path}")
    if measured < threshold:
        print(f"FAIL: the measured coverage {measured:.2f}% is below COV_MIN {threshold:.2f}%")
        return 1
    print(f"PASS: the measured coverage {measured:.2f}% meets COV_MIN {threshold:.2f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
