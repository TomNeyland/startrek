"""Worf parenting rollup - quantifying Klingon dad failures."""

import json
from pathlib import Path
from collections import Counter

from . import register_rollup, load_extractions


@register_rollup("worf-parenting")
def rollup_worf_parenting(workspace: Path) -> dict:
    """Aggregate all Worf parenting failure extractions."""
    extractions_base = workspace / "extractions" / "worf-parenting"

    if not extractions_base.exists():
        return {"error": "No extractions found. Run 'startrek extract worf-parenting' first."}

    all_moments = []
    fail_types = Counter()
    severity_counts = Counter()
    justifications = Counter()
    episodes_with_fails = 0
    devastating_moments = []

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
                episodes_with_fails += 1

            for m in moments:
                ftype = m.get("fail_type", "unknown")
                severity = m.get("severity", "unknown")
                fail_types[ftype] += 1
                severity_counts[severity] += 1

                justification = m.get("worf_justification", "unknown")
                # Normalize common justifications
                if "honor" in justification.lower():
                    justifications["honor"] += 1
                elif "klingon" in justification.lower() or "warrior" in justification.lower():
                    justifications["Klingon tradition"] += 1
                elif "duty" in justification.lower():
                    justifications["duty"] += 1
                else:
                    justifications[justification[:50]] += 1

                moment_record = {
                    "episode": ep.get("episode_num"),
                    "title": ep.get("episode_title"),
                    "series": series,
                    "description": m.get("description"),
                    "type": ftype,
                    "severity": severity,
                    "alexander_reaction": m.get("alexander_reaction"),
                    "worf_justification": m.get("worf_justification"),
                }
                series_moments.append(moment_record)
                all_moments.append(moment_record)

                if severity == "devastating":
                    devastating_moments.append(moment_record)

        by_series[series] = {
            "episodes_analyzed": len(episodes),
            "episodes_with_fails": sum(1 for ep in episodes if ep.get("moments")),
            "total_moments": len(series_moments),
        }

    summary = {
        "total_episodes_analyzed": sum(s["episodes_analyzed"] for s in by_series.values()),
        "episodes_with_parenting_fails": episodes_with_fails,
        "total_moments": len(all_moments),
        "by_fail_type": dict(fail_types.most_common()),
        "by_severity": dict(severity_counts.most_common()),
        "top_justifications": dict(justifications.most_common(15)),
        "by_series": by_series,
        "devastating_moments": devastating_moments,
        "all_moments": all_moments,
    }

    # Save rollup
    output_dir = workspace / "rollups"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "worf-parenting.json"
    output_file.write_text(json.dumps(summary, indent=2))

    return summary
