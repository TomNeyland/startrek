"""Simile extraction - pre-filters with grep, then classifies with LLM."""

import asyncio
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from ..llm import extract
from ..models.similes import EpisodeSimiles
from . import ExtractionStats


SIMILE_PATTERN = r"as [a-z]+ as an? [a-z]+"

SIMILES_PROMPT = """You are analyzing lines from Star Trek transcripts that contain similes in the form "as X as a Y".

For each line, extract:
- line: The full dialogue line (copy verbatim)
- speaker: Who said it (character name, or "STAGE DIRECTION" if not dialogue)
- adjective: The X in "as X as a Y" (e.g., "quiet", "healthy", "ruthless")
- referent: The Y - what's being compared to (e.g., "Rigelian ox", "church mouse", "Borgia")
- referent_type: Classify the referent as one of:
  - fauna: animals, creatures, beasts (ox, mouse, toad, hawk)
  - object: physical things (rock, egg, stump)
  - event: storms, battles, natural phenomena (ice storm, summer's day)
  - person: named individuals or roles (Borgia, Klingon)
  - place: locations
  - abstract: concepts, emotions, ideas
  - other: doesn't fit above
- is_scifi: True if the referent is fictional/sci-fi (Rigelian ox, Zizznian church mouse), False if real (horse, rock)

Focus on the "as X as a Y" comparison. Extract the core comparison even if embedded in longer text."""


@dataclass
class GrepMatch:
    series: str
    episode_num: str
    line: str


def grep_similes(transcripts_base: Path) -> dict[tuple[str, str], list[str]]:
    """Pre-filter all transcripts for simile pattern. Returns {(series, ep_num): [lines]}."""
    matches: dict[tuple[str, str], list[str]] = {}

    for series_dir in sorted(transcripts_base.iterdir()):
        if not series_dir.is_dir():
            continue

        series = series_dir.name

        # Use grep for speed
        result = subprocess.run(
            ["grep", "-riE", SIMILE_PATTERN, str(series_dir)],
            capture_output=True,
            text=True,
        )

        for line in result.stdout.strip().split("\n"):
            if not line:
                continue
            # Format: /path/to/epnum.txt:LINE CONTENT
            match = re.match(r".*/(\d+)\.txt:(.+)", line)
            if match:
                ep_num = match.group(1)
                content = match.group(2).strip()
                key = (series, ep_num)
                if key not in matches:
                    matches[key] = []
                matches[key].append(content)

    return matches


async def extract_similes_batch(
    matches: dict[tuple[str, str], list[str]],
    transcripts_base: Path,
    output_dir: Path,
    progress_callback: Callable[[str, int, int, float], None] | None = None,
    limit: int | None = None,
) -> tuple[list[Path], ExtractionStats]:
    """Extract similes from pre-filtered matches."""
    output_dir.mkdir(parents=True, exist_ok=True)

    # Build list of episodes to process
    to_process = []
    already_done = 0

    for (series, ep_num), lines in sorted(matches.items()):
        series_output = output_dir / series
        series_output.mkdir(parents=True, exist_ok=True)
        output_file = series_output / f"{ep_num}.json"

        if output_file.exists():
            already_done += 1
        else:
            # Get episode title from transcript
            transcript = transcripts_base / series / f"{ep_num}.txt"
            title = f"Episode {ep_num}"
            if transcript.exists():
                first_line = transcript.read_text().split("\n")[0].strip()
                if first_line:
                    title = first_line

            to_process.append({
                "series": series,
                "ep_num": ep_num,
                "title": title,
                "lines": lines,
                "output_file": output_file,
            })

    if limit and len(to_process) > limit:
        to_process = to_process[:limit]

    stats = ExtractionStats()

    if already_done > 0 and progress_callback:
        progress_callback(f"Skipped {already_done} already extracted", 0, len(to_process), 0.0)

    if not to_process:
        return [], stats

    async def process_one(item: dict) -> Path | Exception:
        try:
            # Send just the matching lines to LLM
            content = f"Series: {item['series'].upper()}\nEpisode {item['ep_num']}: {item['title']}\n\nLines containing similes:\n"
            for line in item["lines"]:
                content += f"- {line}\n"

            result = await extract(content, SIMILES_PROMPT, EpisodeSimiles)

            # Fill in episode metadata
            result.data.episode_num = item["ep_num"]
            result.data.episode_title = item["title"]
            result.data.series = item["series"]

            item["output_file"].write_text(result.data.model_dump_json(indent=2))

            await stats.record(result.cost, result.input_tokens, result.output_tokens)
            if progress_callback:
                progress_callback(
                    f"{item['series']}/{item['ep_num']}",
                    stats.completed,
                    len(to_process),
                    stats.total_cost
                )
            return item["output_file"]
        except Exception as e:
            await stats.record_failure()
            if progress_callback:
                progress_callback(
                    f"{item['series']}/{item['ep_num']} FAILED: {e}",
                    stats.completed,
                    len(to_process),
                    stats.total_cost,
                )
            return e

    tasks = [process_one(item) for item in to_process]
    results = await asyncio.gather(*tasks)

    output_files = [r for r in results if isinstance(r, Path)]
    return output_files, stats
