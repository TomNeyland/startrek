"""Extract commands."""

import asyncio
import shutil

import click

from ..crawler import SERIES
from ..extractors import EXTRACTORS, extract_all_episodes
from ..extractors.violence import make_violence_extractor
from ..extractors.creatures import CREATURES_EXTRACTOR
from ..extractors.similes import grep_similes, extract_similes_batch
from ..extractors.obrien_suffering import OBRIEN_SUFFERING_EXTRACTOR
from ..extractors.worf_parenting import WORF_PARENTING_EXTRACTOR


@click.group()
@click.pass_context
def extract(ctx):
    """Extract structured data from transcripts using LLM."""
    pass


@extract.command("violence")
@click.argument("character")
@click.option("--series", required=True, help="Series: tos/tng/ds9/voyager")
@click.option("--limit", type=int, help="Max episodes to process (for testing)")
@click.option("--force", is_flag=True, help="Re-extract even if output exists")
@click.pass_context
def violence(ctx, character: str, series: str, limit: int | None, force: bool):
    """Extract violence/threats for a CHARACTER from a series.

    Examples:
        startrek extract violence "Captain Janeway" --series voyager
        startrek extract violence "Kirk" --series tos --limit 10
    """
    workspace = ctx.obj["workspace"]

    if series not in SERIES:
        click.echo(f"Unknown series: {series}. Use: tos/tng/ds9/voyager")
        return

    show_name = SERIES[series].name
    extractor = make_violence_extractor(character, show_name, [series])

    transcripts_dir = workspace / "transcripts" / series
    # Use character name in output path (sanitized)
    char_slug = character.lower().replace(" ", "-").replace(".", "")
    output_dir = workspace / "extractions" / f"{char_slug}-violence" / series

    if not transcripts_dir.exists():
        click.echo(f"Error: No transcripts at {transcripts_dir}")
        click.echo(f"Run 'startrek download {series}' first.")
        return

    if force and output_dir.exists():
        shutil.rmtree(output_dir)

    click.echo(f"Extracting {character} violence from {show_name}...")
    click.echo(f"Output: {output_dir}\n")

    def progress(ep: str, done: int, total: int, cost: float):
        click.echo(f"[{done}/{total}] {ep} (${cost:.4f})")

    results, stats = asyncio.run(
        extract_all_episodes(transcripts_dir, extractor, output_dir, progress, limit)
    )

    click.echo(f"\n{'='*50}")
    click.echo(f"Completed: {stats.completed}, Failed: {stats.failed}")
    click.echo(f"Cost: ${stats.total_cost:.4f}")
    click.echo(f"Tokens: {stats.total_input_tokens:,} in / {stats.total_output_tokens:,} out")


@extract.command("creatures")
@click.option("--series", default="all", help="Series: tos/tng/ds9/voyager/all")
@click.option("--limit", type=int, help="Max episodes per series (for testing)")
@click.option("--force", is_flag=True, help="Re-extract even if output exists")
@click.pass_context
def creatures(ctx, series: str, limit: int | None, force: bool):
    """Extract creature/animal names from episodes."""
    workspace = ctx.obj["workspace"]
    extractor = CREATURES_EXTRACTOR

    if series == "all":
        series_list = extractor.series
    elif series in SERIES:
        series_list = [series]
    else:
        click.echo(f"Unknown series: {series}")
        return

    grand_cost = 0.0
    grand_episodes = 0

    for s in series_list:
        transcripts_dir = workspace / "transcripts" / s
        output_dir = workspace / "extractions" / "creatures" / s

        if not transcripts_dir.exists():
            click.echo(f"Skipping {s}: no transcripts")
            continue

        if force and output_dir.exists():
            shutil.rmtree(output_dir)

        click.echo(f"\n{'='*50}")
        click.echo(f"Extracting creatures from {SERIES[s].name}...")

        def progress(ep: str, done: int, total: int, cost: float):
            click.echo(f"[{done}/{total}] {ep} (${cost:.4f})")

        results, stats = asyncio.run(
            extract_all_episodes(transcripts_dir, extractor, output_dir, progress, limit)
        )

        click.echo(f"{SERIES[s].name}: {stats.completed} eps, ${stats.total_cost:.4f}")
        grand_cost += stats.total_cost
        grand_episodes += stats.completed

    if len(series_list) > 1:
        click.echo(f"\n{'='*50}")
        click.echo(f"TOTAL: {grand_episodes} episodes, ${grand_cost:.4f}")


@extract.command("similes")
@click.option("--limit", type=int, help="Max episodes to process (for testing)")
@click.option("--force", is_flag=True, help="Re-extract even if output exists")
@click.pass_context
def similes(ctx, limit: int | None, force: bool):
    """Extract 'as X as a Y' similes from all series.

    Pre-filters transcripts with grep, then classifies matches with LLM.
    """
    workspace = ctx.obj["workspace"]
    transcripts_dir = workspace / "transcripts"
    output_dir = workspace / "extractions" / "similes"

    if not transcripts_dir.exists():
        click.echo(f"Error: No transcripts at {transcripts_dir}")
        return

    if force and output_dir.exists():
        shutil.rmtree(output_dir)

    click.echo("Grepping for 'as X as a Y' patterns...")
    matches = grep_similes(transcripts_dir)

    total_matches = sum(len(lines) for lines in matches.values())
    click.echo(f"Found {total_matches} matches in {len(matches)} episodes\n")

    if not matches:
        click.echo("No similes found.")
        return

    def progress(ep: str, done: int, total: int, cost: float):
        click.echo(f"[{done}/{total}] {ep} (${cost:.4f})")

    results, stats = asyncio.run(
        extract_similes_batch(matches, transcripts_dir, output_dir, progress, limit)
    )

    click.echo(f"\n{'='*50}")
    click.echo(f"Completed: {stats.completed}, Failed: {stats.failed}")
    click.echo(f"Cost: ${stats.total_cost:.4f}")
    click.echo(f"Tokens: {stats.total_input_tokens:,} in / {stats.total_output_tokens:,} out")


def count_obrien_lines(transcript_path) -> int:
    """Count O'Brien dialogue lines in a transcript."""
    try:
        content = transcript_path.read_text()
        return sum(1 for line in content.split('\n') if line.startswith("O'BRIEN:"))
    except Exception:
        return 0


@extract.command("obrien-suffering")
@click.option("--series", default="all", help="Series: tng/ds9/all")
@click.option("--limit", type=int, help="Max episodes per series (for testing)")
@click.option("--min-lines", type=int, default=0, help="Min O'Brien dialogue lines to process episode")
@click.option("--force", is_flag=True, help="Re-extract even if output exists")
@click.pass_context
def obrien_suffering(ctx, series: str, limit: int | None, min_lines: int, force: bool):
    """Extract O'Brien suffering moments. O'Brien must suffer."""
    workspace = ctx.obj["workspace"]
    extractor = OBRIEN_SUFFERING_EXTRACTOR

    if series == "all":
        series_list = extractor.series
    elif series in extractor.series:
        series_list = [series]
    else:
        click.echo(f"O'Brien appears in: {', '.join(extractor.series)}")
        return

    grand_cost = 0.0
    grand_episodes = 0
    grand_skipped = 0

    for s in series_list:
        transcripts_dir = workspace / "transcripts" / s
        output_dir = workspace / "extractions" / "obrien-suffering" / s

        if not transcripts_dir.exists():
            click.echo(f"Skipping {s}: no transcripts")
            continue

        if force and output_dir.exists():
            shutil.rmtree(output_dir)

        # Prefilter by O'Brien line count
        all_transcripts = sorted(transcripts_dir.glob("*.txt"))
        if min_lines > 0:
            filtered = [(t, count_obrien_lines(t)) for t in all_transcripts]
            transcripts = [t for t, c in filtered if c >= min_lines]
            skipped = len(all_transcripts) - len(transcripts)
            grand_skipped += skipped
            click.echo(f"\n{'='*50}")
            click.echo(f"{SERIES[s].name}: {len(transcripts)} episodes with >={min_lines} O'Brien lines (skipping {skipped})")
        else:
            transcripts = all_transcripts
            click.echo(f"\n{'='*50}")
            click.echo(f"Extracting O'Brien suffering from {SERIES[s].name}...")

        if not transcripts:
            continue

        # Extract directly from filtered list
        from ..extractors import extract_episode, ExtractionStats

        output_dir.mkdir(parents=True, exist_ok=True)

        to_process = []
        for t in transcripts:
            output_file = output_dir / f"{t.stem}.json"
            if not output_file.exists():
                to_process.append(t)

        if limit and len(to_process) > limit:
            to_process = to_process[:limit]

        stats = ExtractionStats()

        async def run_extractions():
            async def process_one(t):
                try:
                    out, cost, inp, outp = await extract_episode(t, extractor, output_dir)
                    await stats.record(cost, inp, outp)
                    click.echo(f"[{stats.completed}/{len(to_process)}] {t.stem} (${stats.total_cost:.4f})")
                    return out
                except Exception as e:
                    await stats.record_failure()
                    click.echo(f"[{stats.completed}/{len(to_process)}] {t.stem} FAILED: {e}")
                    return None

            tasks = [process_one(t) for t in to_process]
            return await asyncio.gather(*tasks)

        asyncio.run(run_extractions())

        click.echo(f"{SERIES[s].name}: {stats.completed} eps, ${stats.total_cost:.4f}")
        grand_cost += stats.total_cost
        grand_episodes += stats.completed

    click.echo(f"\n{'='*50}")
    if grand_skipped > 0:
        click.echo(f"Skipped {grand_skipped} episodes with <{min_lines} O'Brien lines")
    click.echo(f"TOTAL: {grand_episodes} episodes, ${grand_cost:.4f}")


def count_worf_alexander_lines(transcript_path) -> int:
    """Count Worf or Alexander dialogue lines in a transcript."""
    try:
        content = transcript_path.read_text()
        worf = sum(1 for line in content.split('\n') if line.startswith("WORF:"))
        alexander = sum(1 for line in content.split('\n') if line.startswith("ALEXANDER:"))
        return worf + alexander
    except Exception:
        return 0


@extract.command("worf-parenting")
@click.option("--series", default="all", help="Series: tng/ds9/all")
@click.option("--limit", type=int, help="Max episodes per series (for testing)")
@click.option("--min-lines", type=int, default=0, help="Min Worf+Alexander lines to process")
@click.option("--force", is_flag=True, help="Re-extract even if output exists")
@click.pass_context
def worf_parenting(ctx, series: str, limit: int | None, min_lines: int, force: bool):
    """Extract Worf's parenting failures. Worst dad in the quadrant."""
    workspace = ctx.obj["workspace"]
    extractor = WORF_PARENTING_EXTRACTOR

    if series == "all":
        series_list = extractor.series
    elif series in extractor.series:
        series_list = [series]
    else:
        click.echo(f"Worf appears in: {', '.join(extractor.series)}")
        return

    grand_cost = 0.0
    grand_episodes = 0
    grand_skipped = 0

    for s in series_list:
        transcripts_dir = workspace / "transcripts" / s
        output_dir = workspace / "extractions" / "worf-parenting" / s

        if not transcripts_dir.exists():
            click.echo(f"Skipping {s}: no transcripts")
            continue

        if force and output_dir.exists():
            shutil.rmtree(output_dir)

        # Prefilter by Worf+Alexander line count
        all_transcripts = sorted(transcripts_dir.glob("*.txt"))
        if min_lines > 0:
            filtered = [(t, count_worf_alexander_lines(t)) for t in all_transcripts]
            transcripts = [t for t, c in filtered if c >= min_lines]
            skipped = len(all_transcripts) - len(transcripts)
            grand_skipped += skipped
            click.echo(f"\n{'='*50}")
            click.echo(f"{SERIES[s].name}: {len(transcripts)} episodes with >={min_lines} Worf/Alexander lines (skipping {skipped})")
        else:
            transcripts = all_transcripts
            click.echo(f"\n{'='*50}")
            click.echo(f"Extracting Worf parenting fails from {SERIES[s].name}...")

        if not transcripts:
            continue

        from ..extractors import extract_episode, ExtractionStats

        output_dir.mkdir(parents=True, exist_ok=True)

        to_process = []
        for t in transcripts:
            output_file = output_dir / f"{t.stem}.json"
            if not output_file.exists():
                to_process.append(t)

        if limit and len(to_process) > limit:
            to_process = to_process[:limit]

        stats = ExtractionStats()

        async def run_extractions():
            async def process_one(t):
                try:
                    out, cost, inp, outp = await extract_episode(t, extractor, output_dir)
                    await stats.record(cost, inp, outp)
                    click.echo(f"[{stats.completed}/{len(to_process)}] {t.stem} (${stats.total_cost:.4f})")
                    return out
                except Exception as e:
                    await stats.record_failure()
                    click.echo(f"[{stats.completed}/{len(to_process)}] {t.stem} FAILED: {e}")
                    return None

            tasks = [process_one(t) for t in to_process]
            return await asyncio.gather(*tasks)

        asyncio.run(run_extractions())

        click.echo(f"{SERIES[s].name}: {stats.completed} eps, ${stats.total_cost:.4f}")
        grand_cost += stats.total_cost
        grand_episodes += stats.completed

    click.echo(f"\n{'='*50}")
    if grand_skipped > 0:
        click.echo(f"Skipped {grand_skipped} episodes with <{min_lines} Worf/Alexander lines")
    click.echo(f"TOTAL: {grand_episodes} episodes, ${grand_cost:.4f}")
