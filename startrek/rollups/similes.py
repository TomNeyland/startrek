"""Similes rollup - aggregate all simile extractions."""

import json
from pathlib import Path
from collections import Counter

from . import register_rollup, load_extractions


@register_rollup("similes")
def rollup_similes(workspace: Path) -> dict:
    """Aggregate all simile extractions into a summary."""
    extractions_base = workspace / "extractions" / "similes"

    if not extractions_base.exists():
        return {"error": "No extractions found"}

    all_similes = []
    by_type = Counter()
    by_adjective = Counter()
    by_series = {}
    scifi_count = 0

    for series_dir in sorted(extractions_base.iterdir()):
        if not series_dir.is_dir():
            continue

        series = series_dir.name
        episodes = load_extractions(series_dir)
        series_similes = []

        for ep in episodes:
            similes = ep.get("similes", [])
            for s in similes:
                referent_type = s.get("referent_type", "other")
                adjective = s.get("adjective", "unknown")
                by_type[referent_type] += 1
                by_adjective[adjective] += 1

                if s.get("is_scifi"):
                    scifi_count += 1

                series_similes.append(s)
                all_similes.append({
                    "series": series,
                    "episode": ep.get("episode_num"),
                    "speaker": s.get("speaker"),
                    "adjective": adjective,
                    "referent": s.get("referent"),
                    "referent_type": referent_type,
                    "is_scifi": s.get("is_scifi", False),
                    "line": s.get("line", "")[:150],
                })

        by_series[series] = {
            "episodes": len(episodes),
            "similes": len(series_similes),
        }

    summary = {
        "total_similes": len(all_similes),
        "scifi_similes": scifi_count,
        "by_type": dict(by_type.most_common()),
        "by_adjective": dict(by_adjective.most_common(30)),
        "by_series": by_series,
        "similes": all_similes,
    }

    # Save rollup
    output_dir = workspace / "rollups"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "similes.json"
    output_file.write_text(json.dumps(summary, indent=2))

    # Save fauna-only to separate file
    fauna_similes = [s for s in all_similes if s.get("referent_type") == "fauna"]
    fauna_file = output_dir / "similes-fauna.json"
    fauna_file.write_text(json.dumps(fauna_similes, indent=2))

    # Save scifi-only to separate file
    scifi_similes = [s for s in all_similes if s.get("is_scifi")]
    scifi_file = output_dir / "similes-scifi.json"
    scifi_file.write_text(json.dumps(scifi_similes, indent=2))

    summary["fauna_count"] = len(fauna_similes)

    return summary
