"""Inject a deliberate ruff violation into the sample backend.

The script creates a module that the pipeline lints but the test suite never
imports. The module carries two unused imports (F401) and one unused local
variable (F841), so the `ruff check backend` step turns red on real lint
rules rather than on a syntax error. Running the script twice does not
duplicate the injected lines.
"""

from __future__ import annotations

import sys
from pathlib import Path

MARKER = "ruff-violation-injected-by-the-ci-negative-control"

VIOLATION_LINES = [
    "# Deliberately broken module used to prove that the lint job turns red.",
    "",
    "import os  # {marker}",
    "import sys  # {marker}",
    "",
    "",
    "def _unused_helper() -> None:  # {marker}",
    "    unused_local = 1  # {marker}",
    "    return None",
]


def inject(target: Path) -> bool:
    """Create the broken module; return True when the file changed."""
    if target.exists() and MARKER in target.read_text(encoding="utf-8"):
        print(f"{target} already carries the injected violation")
        return False
    target.parent.mkdir(parents=True, exist_ok=True)
    body = "\n".join(line.format(marker=MARKER) for line in VIOLATION_LINES)
    target.write_text(body + "\n", encoding="utf-8")
    print(f"injected a ruff violation into {target}")
    return True


def main(argv: list[str]) -> int:
    """Inject the violation and report what happened."""
    target = Path(argv[1]) if len(argv) > 1 else Path("backend/app/_negative_control.py")
    inject(target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
