"""Private OS application-data paths for OfferFlow Local."""
from __future__ import annotations

import os
import platform
from pathlib import Path


def data_dir() -> Path:
    configured = os.getenv("OFFERFLOW_DATA_DIR")
    if configured:
        return Path(configured).expanduser().resolve()

    system = platform.system()
    if system == "Darwin":
        return Path.home() / "Library" / "Application Support" / "OfferFlow"
    if system == "Windows":
        root = Path(os.getenv("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        return root / "OfferFlow"
    return Path(os.getenv("XDG_DATA_HOME", Path.home() / ".local" / "share")) / "OfferFlow"


def database_path() -> Path:
    return data_dir() / "offers.sqlite3"
