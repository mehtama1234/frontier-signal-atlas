#!/usr/bin/env python3
"""CLI entry point for the shared read-only hardware bundle verifier."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "platform" / "backend"))

from app.services.hardware_bundle_verifier import main


if __name__ == "__main__":
    raise SystemExit(main())
