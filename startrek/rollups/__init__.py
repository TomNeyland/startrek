"""Rollup functions for aggregating extraction results."""

import json
from pathlib import Path
from typing import Any

from pydantic import BaseModel


def load_extractions(extractions_dir: Path) -> list[dict[str, Any]]:
    """Load all extraction JSON files from a directory."""
    results = []
    for f in sorted(extractions_dir.glob("*.json")):
        results.append(json.loads(f.read_text()))
    return results


# Registry of rollup functions
ROLLUPS: dict[str, callable] = {}


def register_rollup(name: str):
    """Decorator to register a rollup function."""
    def decorator(fn):
        ROLLUPS[name] = fn
        return fn
    return decorator


# Import rollups to register them
from . import violence, creatures, similes, combined_similes, obrien_suffering, worf_parenting
