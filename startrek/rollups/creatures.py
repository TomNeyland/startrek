"""Creatures rollup - aggregate all creature extractions."""

import json
from pathlib import Path
from collections import Counter

from . import register_rollup, load_extractions


@register_rollup("creatures")
def rollup_creatures(workspace: Path) -> dict:
    """Aggregate all creature extractions into a summary."""
    extractions_base = workspace / "extractions" / "creatures"

    if not extractions_base.exists():
        return {"error": "No extractions found"}

    all_creatures = []
    creature_names = Counter()
    creature_types = Counter()
    by_series = {}

    for series_dir in sorted(extractions_base.iterdir()):
        if not series_dir.is_dir():
            continue

        series = series_dir.name
        episodes = load_extractions(series_dir)
        series_creatures = []

        for ep in episodes:
            creatures = ep.get("creatures", [])
            for c in creatures:
                name = c.get("name", "unknown")
                ctype = c.get("creature_type", "unknown")
                creature_names[name] += 1
                creature_types[ctype] += 1
                series_creatures.append({
                    "name": name,
                    "type": ctype,
                    "episode": ep.get("episode_num"),
                })
                all_creatures.append({
                    "name": name,
                    "type": ctype,
                    "series": series,
                    "episode": ep.get("episode_num"),
                    "context": c.get("context", "")[:100],
                    "is_simile": c.get("is_simile", False),
                    "lines": c.get("lines", []),
                })

        by_series[series] = {
            "episodes": len(episodes),
            "creatures": len(series_creatures),
        }

    summary = {
        "total_creatures": len(all_creatures),
        "unique_names": len(creature_names),
        "by_type": dict(creature_types.most_common()),
        "by_series": by_series,
        "most_common": dict(creature_names.most_common(50)),
        "creatures": all_creatures,
    }

    # Save rollup
    output_dir = workspace / "rollups"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "creatures.json"
    output_file.write_text(json.dumps(summary, indent=2))

    # Save similes to separate file
    similes = [c for c in all_creatures if c.get("is_simile")]
    similes_file = output_dir / "creature-similes.json"
    similes_file.write_text(json.dumps(similes, indent=2))
    summary["similes_count"] = len(similes)

    return summary
