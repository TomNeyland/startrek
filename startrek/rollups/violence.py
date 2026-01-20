"""Violence rollup - aggregate all violence extractions."""

import json
from pathlib import Path
from collections import Counter

from . import register_rollup, load_extractions


@register_rollup("janeway-violence")
def rollup_janeway_violence(workspace: Path) -> dict:
    """Aggregate all Janeway violence extractions into a summary."""
    extractions_dir = workspace / "extractions" / "captain-janeway-violence" / "voyager"

    if not extractions_dir.exists():
        return {"error": "No extractions found"}

    episodes = load_extractions(extractions_dir)

    all_moments = []
    violence_types = Counter()
    episodes_with_violence = 0

    for ep in episodes:
        moments = ep.get("moments", [])
        if moments:
            episodes_with_violence += 1
        for m in moments:
            violence_types[m.get("violence_type", "unknown")] += 1
            all_moments.append({
                "episode": ep.get("episode_num"),
                "title": ep.get("episode_title"),
                "target": m.get("target"),
                "type": m.get("violence_type"),
                "lines": m.get("lines", [])[:2],  # First 2 lines only
            })

    summary = {
        "total_episodes": len(episodes),
        "episodes_with_violence": episodes_with_violence,
        "total_moments": len(all_moments),
        "by_type": dict(violence_types.most_common()),
        "moments": all_moments,
    }

    # Save rollup
    output_dir = workspace / "rollups"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "janeway-violence.json"
    output_file.write_text(json.dumps(summary, indent=2))

    return summary
