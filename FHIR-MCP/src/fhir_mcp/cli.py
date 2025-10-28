"""Small CLI for demonstrating the package."""
from __future__ import annotations

import json
import sys
from .utils import extract_patient_id


def main(argv: list[str] | None = None) -> int:
    argv = list(argv or sys.argv[1:])
    if not argv:
        print("Usage: fhir-mcp <path-to-patient-json>")
        return 2

    path = argv[0]
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except Exception as e:
        print(f"Failed to read {path}: {e}")
        return 1

    pid = extract_patient_id(data)
    if pid is None:
        print("No patient id found")
        return 3

    print(pid)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
