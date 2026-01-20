"""Extraction types and common extraction logic."""

import asyncio
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from pydantic import BaseModel

from ..llm import extract


@dataclass
class ExtractionStats:
    completed: int = 0
    failed: int = 0
    total_cost: float = 0.0
    total_input_tokens: int = 0
    total_output_tokens: int = 0
    _lock: asyncio.Lock = field(default_factory=asyncio.Lock)

    async def record(self, cost: float, input_tokens: int, output_tokens: int):
        async with self._lock:
            self.completed += 1
            self.total_cost += cost
            self.total_input_tokens += input_tokens
            self.total_output_tokens += output_tokens

    async def record_failure(self):
        async with self._lock:
            self.failed += 1


@dataclass
class Extractor:
    """Configuration for an extraction type."""
    name: str
    prompt: str
    model: type[BaseModel]
    series: list[str]  # Which series this applies to


# Registry (optional - for discoverability)
EXTRACTORS: dict[str, Extractor] = {}


async def extract_episode(
    transcript_path: Path,
    extractor: Extractor,
    output_dir: Path,
) -> tuple[Path, float, int, int]:
    """Extract structured data from a single episode transcript."""
    content = transcript_path.read_text()
    ep_num = transcript_path.stem

    first_line = content.split("\n")[0].strip()
    episode_title = first_line if first_line else f"Episode {ep_num}"

    full_content = f"Episode {ep_num}: {episode_title}\n\n{content}"

    result = await extract(full_content, extractor.prompt, extractor.model)

    result.data.episode_num = ep_num
    result.data.episode_title = episode_title

    output_file = output_dir / f"{ep_num}.json"
    output_file.write_text(result.data.model_dump_json(indent=2))

    return output_file, result.cost, result.input_tokens, result.output_tokens


async def extract_all_episodes(
    transcripts_dir: Path,
    extractor: Extractor,
    output_dir: Path,
    progress_callback: Callable[[str, int, int, float], None] | None = None,
    limit: int | None = None,
) -> tuple[list[Path], ExtractionStats]:
    """Extract from all episodes in a directory, massively parallel."""
    output_dir.mkdir(parents=True, exist_ok=True)

    transcript_files = sorted(transcripts_dir.glob("*.txt"))
    total = len(transcript_files)

    to_process = []
    already_done = 0
    for tf in transcript_files:
        output_file = output_dir / f"{tf.stem}.json"
        if not output_file.exists():
            to_process.append(tf)
        else:
            already_done += 1

    remaining = len(to_process)
    if limit and len(to_process) > limit:
        to_process = to_process[:limit]

    stats = ExtractionStats()

    if already_done > 0 and progress_callback:
        progress_callback(f"Skipped {already_done} already extracted", 0, len(to_process), 0.0)
    if limit and remaining > limit and progress_callback:
        progress_callback(f"Processing {limit} of {remaining} remaining", 0, len(to_process), 0.0)

    if not to_process:
        return [], stats

    async def process_one(tf: Path) -> Path | Exception:
        try:
            output_file, cost, input_tokens, output_tokens = await extract_episode(
                tf, extractor, output_dir
            )
            await stats.record(cost, input_tokens, output_tokens)
            if progress_callback:
                progress_callback(
                    tf.stem, stats.completed, len(to_process), stats.total_cost
                )
            return output_file
        except Exception as e:
            await stats.record_failure()
            if progress_callback:
                progress_callback(
                    f"{tf.stem} FAILED", stats.completed, len(to_process), stats.total_cost
                )
            return e

    tasks = [process_one(tf) for tf in to_process]
    results = await asyncio.gather(*tasks)

    output_files = [r for r in results if isinstance(r, Path)]
    return output_files, stats
