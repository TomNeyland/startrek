"""Combined similes rollup - merges both extraction paths."""

import json
from pathlib import Path
from collections import Counter

from . import register_rollup


@register_rollup("combined-similes")
def rollup_combined_similes(workspace: Path) -> dict:
    """Combine similes from both 'as X as Y' and 'like a [creature]' extractions."""

    all_similes = []

    # Source 1: similes extractor (as X as a Y pattern)
    similes_dir = workspace / "extractions" / "similes"
    if similes_dir.exists():
        for series_dir in sorted(similes_dir.iterdir()):
            if not series_dir.is_dir():
                continue
            series = series_dir.name
            for f in sorted(series_dir.glob("*.json")):
                ep = json.loads(f.read_text())
                for s in ep.get("similes", []):
                    # Only include fauna
                    if s.get("referent_type") == "fauna":
                        all_similes.append({
                            "source": "as_x_as_y",
                            "series": series,
                            "episode": ep.get("episode_num"),
                            "speaker": s.get("speaker"),
                            "creature": s.get("referent"),
                            "is_scifi": s.get("is_scifi", False),
                            "line": s.get("line", ""),
                            "pattern": f"as {s.get('adjective', '?')} as a {s.get('referent', '?')}",
                        })

    # Source 2: creatures extractor (like a [creature] pattern)
    creatures_dir = workspace / "extractions" / "creatures"
    if creatures_dir.exists():
        for series_dir in sorted(creatures_dir.iterdir()):
            if not series_dir.is_dir():
                continue
            series = series_dir.name
            for f in sorted(series_dir.glob("*.json")):
                ep = json.loads(f.read_text())
                for c in ep.get("creatures", []):
                    if c.get("is_simile"):
                        all_similes.append({
                            "source": "like_a",
                            "series": series,
                            "episode": ep.get("episode_num"),
                            "speaker": "UNKNOWN",  # creatures doesn't track speaker
                            "creature": c.get("name"),
                            "is_scifi": c.get("creature_type") not in ["animal"],  # non-animal = scifi
                            "line": c.get("lines", [""])[0] if c.get("lines") else "",
                            "pattern": f"like a {c.get('name', '?')}",
                        })

    # Dedupe by line (same line might be caught by both)
    seen_lines = set()
    deduped = []
    for s in all_similes:
        line_key = s["line"][:50]  # First 50 chars as key
        if line_key not in seen_lines:
            seen_lines.add(line_key)
            deduped.append(s)

    # Stats
    by_source = Counter(s["source"] for s in deduped)
    by_series = Counter(s["series"] for s in deduped)
    scifi_count = sum(1 for s in deduped if s["is_scifi"])

    # Group creatures
    creatures = Counter(s["creature"] for s in deduped)

    summary = {
        "total": len(deduped),
        "scifi": scifi_count,
        "real": len(deduped) - scifi_count,
        "by_source": dict(by_source),
        "by_series": dict(by_series),
        "creatures": dict(creatures.most_common(50)),
        "similes": deduped,
    }

    # Save
    output_dir = workspace / "rollups"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Main combined file
    output_file = output_dir / "combined-similes.json"
    output_file.write_text(json.dumps(summary, indent=2))

    # Scifi-only
    scifi = [s for s in deduped if s["is_scifi"]]
    scifi_file = output_dir / "combined-similes-scifi.json"
    scifi_file.write_text(json.dumps(scifi, indent=2))

    return summary
