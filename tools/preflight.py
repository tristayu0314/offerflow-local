#!/usr/bin/env python3
"""Read-only OfferFlow Local environment check."""
from __future__ import annotations
import os
import platform
import shutil
import sqlite3
import sys
from pathlib import Path


def default_data_dir() -> Path:
    if os.getenv("OFFERFLOW_DATA_DIR"):
        return Path(os.environ["OFFERFLOW_DATA_DIR"]).expanduser()
    system = platform.system()
    if system == "Darwin":
        return Path.home() / "Library" / "Application Support" / "OfferFlow"
    if system == "Windows":
        root = os.getenv("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        return Path(root) / "OfferFlow"
    return Path(os.getenv("XDG_DATA_HOME", Path.home() / ".local" / "share")) / "OfferFlow"


def main() -> int:
    ok = sys.version_info >= (3, 10)
    print("OfferFlow Local preflight")
    print(f"- Python: {platform.python_version()} ({'OK' if ok else '3.10+ required'})")
    print(f"- Platform: {platform.platform()}")
    print(f"- SQLite: {sqlite3.sqlite_version}")
    print(f"- Data directory: {default_data_dir()}")
    print(f"- Git: {shutil.which('git') or 'not found'}")
    print("- Cloudflare required: no")
    print("- AI account required: no")
    print("\nNo files or settings were changed.")
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
