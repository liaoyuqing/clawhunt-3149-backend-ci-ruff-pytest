"""Lower the measured coverage on purpose so the coverage gate turns red.

Two modes are available:

* `module` (default) - writes a module into the application package that
  the test suite never imports. The module carries many executable lines,
  so a real pytest run with `--cov=app` measures a much lower line rate.
* `report` - rewrites an existing Cobertura report so that fewer lines are
  reported as covered. Useful when only the gate behaviour is of interest.

Neither mode touches the real report of a green run by default.
"""

from __future__ import annotations

import sys
from pathlib import Path

MARKER = "coverage-injection-used-by-the-ci-negative-control"


def write_sink_module(target: Path, statements: int) -> None:
    """Write an application module with `statements` uncovered statements."""
    body = [f"# {MARKER}", ""]
    for index in range(statements):
        body.append(f"def sink_{index:03d}() -> int:")
        body.append(f"    value = {index} + 1")
        body.append("    return value")
        body.append("")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(body), encoding="utf-8")
    print(f"wrote {target} with {statements} uncovered functions")


def build_report(total: int, covered: int) -> str:
    """Return a coverage report where most lines are not covered."""
    line_entries = []
    for index in range(total):
        hits = "1" if index < covered else "0"
        line_entries.append(f'    <line number="{index + 1}" hits="{hits}"/>')
    rate = covered / total
    header = (
        f'<coverage version="7.0" timestamp="0" lines-valid="{total}" '
        f'lines-covered="{covered}" line-rate="{rate:.4f}">'
    )
    body = "\n".join(line_entries)
    return f'<?xml version="1.0" ?>\n{header}\n  <packages/>\n  <sources/>\n{body}\n</coverage>\n'


def main(argv: list[str]) -> int:
    """Run the requested injection mode."""
    mode = argv[1] if len(argv) > 1 else "module"
    if mode == "module":
        target = Path(argv[2]) if len(argv) > 2 else Path("backend/app/_coverage_sink.py")
        statements = int(argv[3]) if len(argv) > 3 else 120
        write_sink_module(target, statements)
        return 0
    if mode == "report":
        report = Path(argv[2]) if len(argv) > 2 else Path("backend/coverage-low.xml")
        covered = int(argv[3]) if len(argv) > 3 else 50
        report.write_text(build_report(144, covered), encoding="utf-8")
        print(f"wrote {report} with {covered} of 144 lines covered")
        return 0
    print("usage: inject_coverage_drop.py [module|report] [target] [count]")
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
