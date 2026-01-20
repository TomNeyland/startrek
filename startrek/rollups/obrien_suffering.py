"""O'Brien Must Suffer rollup - quantifying the cruelty."""

import json
from pathlib import Path
from collections import Counter

from . import register_rollup, load_extractions


@register_rollup("obrien-suffering")
def rollup_obrien_suffering(workspace: Path) -> dict:
    """Aggregate all O'Brien suffering extractions into a summary."""
    extractions_base = workspace / "extractions" / "obrien-suffering"

    if not extractions_base.exists():
        return {"error": "No extractions found. Run 'startrek extract obrien-suffering' first."}

    all_moments = []
    suffering_types = Counter()
    severity_counts = Counter()
    inflicted_by = Counter()
    episodes_with_suffering = 0
    wtf_moments = []
    extreme_moments = []

    by_series = {}

    for series_dir in sorted(extractions_base.iterdir()):
        if not series_dir.is_dir():
            continue

        series = series_dir.name
        episodes = load_extractions(series_dir)
        series_moments = []

        for ep in episodes:
            moments = ep.get("moments", [])
            if moments:
                episodes_with_suffering += 1

            for m in moments:
                stype = m.get("suffering_type", "unknown")
                severity = m.get("severity", "unknown")
                suffering_types[stype] += 1
                severity_counts[severity] += 1
                inflicted_by[m.get("inflicted_by", "unknown")] += 1

                moment_record = {
                    "episode": ep.get("episode_num"),
                    "title": ep.get("episode_title"),
                    "series": series,
                    "description": m.get("description"),
                    "type": stype,
                    "severity": severity,
                    "inflicted_by": m.get("inflicted_by"),
                }
                series_moments.append(moment_record)
                all_moments.append(moment_record)

                if stype == "wtf":
                    wtf_moments.append(moment_record)
                if severity == "extreme":
                    extreme_moments.append(moment_record)

        by_series[series] = {
            "episodes_analyzed": len(episodes),
            "episodes_with_suffering": sum(1 for ep in episodes if ep.get("moments")),
            "total_moments": len(series_moments),
        }

    summary = {
        "total_episodes_analyzed": sum(s["episodes_analyzed"] for s in by_series.values()),
        "episodes_with_suffering": episodes_with_suffering,
        "total_moments": len(all_moments),
        "by_type": dict(suffering_types.most_common()),
        "by_severity": dict(severity_counts.most_common()),
        "top_inflictors": dict(inflicted_by.most_common(20)),
        "by_series": by_series,
        "wtf_moments": wtf_moments,
        "extreme_moments": extreme_moments,
        "all_moments": all_moments,
    }

    # Save rollup
    output_dir = workspace / "rollups"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "obrien-suffering.json"
    output_file.write_text(json.dumps(summary, indent=2))

    return summary
