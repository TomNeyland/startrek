"""Rollup commands."""

import click

from ..rollups import ROLLUPS


@click.group()
@click.pass_context
def rollup(ctx):
    """Aggregate extraction results into summaries."""
    pass


@rollup.command("janeway-violence")
@click.pass_context
def janeway_violence(ctx):
    """Rollup Janeway violence extractions."""
    workspace = ctx.obj["workspace"]
    fn = ROLLUPS["janeway-violence"]

    click.echo("Rolling up Janeway violence...")
    summary = fn(workspace)

    if "error" in summary:
        click.echo(f"Error: {summary['error']}")
        return

    click.echo(f"Episodes analyzed: {summary['total_episodes']}")
    click.echo(f"Episodes with violence: {summary['episodes_with_violence']}")
    click.echo(f"Total moments: {summary['total_moments']}")
    click.echo(f"\nBy type:")
    for t, count in summary["by_type"].items():
        click.echo(f"  {t}: {count}")

    output = workspace / "rollups" / "janeway-violence.json"
    click.echo(f"\nSaved to: {output}")


@rollup.command("creatures")
@click.pass_context
def creatures(ctx):
    """Rollup creature extractions."""
    workspace = ctx.obj["workspace"]
    fn = ROLLUPS["creatures"]

    click.echo("Rolling up creatures...")
    summary = fn(workspace)

    if "error" in summary:
        click.echo(f"Error: {summary['error']}")
        return

    click.echo(f"Total creatures found: {summary['total_creatures']}")
    click.echo(f"Unique names: {summary['unique_names']}")

    click.echo(f"\nBy series:")
    for s, data in summary["by_series"].items():
        click.echo(f"  {s}: {data['creatures']} creatures in {data['episodes']} episodes")

    click.echo(f"\nBy type:")
    for t, count in summary["by_type"].items():
        click.echo(f"  {t}: {count}")

    click.echo(f"\nTop 10 most common:")
    for name, count in list(summary["most_common"].items())[:10]:
        click.echo(f"  {name}: {count}")

    output = workspace / "rollups" / "creatures.json"
    click.echo(f"\nSaved to: {output}")


@rollup.command("similes")
@click.pass_context
def similes(ctx):
    """Rollup simile extractions."""
    workspace = ctx.obj["workspace"]
    fn = ROLLUPS["similes"]

    click.echo("Rolling up similes...")
    summary = fn(workspace)

    if "error" in summary:
        click.echo(f"Error: {summary['error']}")
        return

    click.echo(f"Total similes: {summary['total_similes']}")
    click.echo(f"Sci-fi referents: {summary['scifi_similes']}")
    click.echo(f"Fauna referents: {summary.get('fauna_count', 0)}")

    click.echo(f"\nBy series:")
    for s, data in summary["by_series"].items():
        click.echo(f"  {s}: {data['similes']} similes in {data['episodes']} episodes")

    click.echo(f"\nBy referent type:")
    for t, count in summary["by_type"].items():
        click.echo(f"  {t}: {count}")

    click.echo(f"\nTop 15 adjectives:")
    for adj, count in list(summary["by_adjective"].items())[:15]:
        click.echo(f"  {adj}: {count}")

    output = workspace / "rollups" / "similes.json"
    click.echo(f"\nSaved to: {output}")
    click.echo(f"Also: similes-fauna.json, similes-scifi.json")


@rollup.command("combined-similes")
@click.pass_context
def combined_similes(ctx):
    """Combine fauna similes from both extraction paths."""
    workspace = ctx.obj["workspace"]
    fn = ROLLUPS["combined-similes"]

    click.echo("Combining similes from both extractors...")
    summary = fn(workspace)

    if "error" in summary:
        click.echo(f"Error: {summary['error']}")
        return

    click.echo(f"Total fauna similes: {summary['total']}")
    click.echo(f"  Sci-fi creatures: {summary['scifi']}")
    click.echo(f"  Real animals: {summary['real']}")

    click.echo(f"\nBy source:")
    for src, count in summary["by_source"].items():
        click.echo(f"  {src}: {count}")

    click.echo(f"\nBy series:")
    for s, count in summary["by_series"].items():
        click.echo(f"  {s}: {count}")

    click.echo(f"\nTop creatures:")
    for creature, count in list(summary["creatures"].items())[:15]:
        click.echo(f"  {creature}: {count}")

    output = workspace / "rollups" / "combined-similes.json"
    click.echo(f"\nSaved to: {output}")
    click.echo(f"Also: combined-similes-scifi.json")


@rollup.command("obrien-suffering")
@click.pass_context
def obrien_suffering(ctx):
    """Rollup O'Brien suffering extractions. O'Brien must suffer."""
    workspace = ctx.obj["workspace"]
    fn = ROLLUPS["obrien-suffering"]

    click.echo("Rolling up O'Brien's suffering...")
    summary = fn(workspace)

    if "error" in summary:
        click.echo(f"Error: {summary['error']}")
        return

    click.echo(f"Episodes analyzed: {summary['total_episodes_analyzed']}")
    click.echo(f"Episodes with suffering: {summary['episodes_with_suffering']}")
    click.echo(f"Total suffering moments: {summary['total_moments']}")

    click.echo(f"\nBy series:")
    for s, data in summary["by_series"].items():
        click.echo(f"  {s}: {data['total_moments']} moments in {data['episodes_with_suffering']}/{data['episodes_analyzed']} episodes")

    click.echo(f"\nBy type:")
    for t, count in summary["by_type"].items():
        click.echo(f"  {t}: {count}")

    click.echo(f"\nBy severity:")
    for sev, count in summary["by_severity"].items():
        click.echo(f"  {sev}: {count}")

    click.echo(f"\nTop inflictors of suffering:")
    for who, count in list(summary["top_inflictors"].items())[:10]:
        click.echo(f"  {who}: {count}")

    if summary["wtf_moments"]:
        click.echo(f"\nWTF moments ({len(summary['wtf_moments'])}):")
        for m in summary["wtf_moments"][:5]:
            click.echo(f"  - {m['title']}: {m['description'][:60]}...")

    output = workspace / "rollups" / "obrien-suffering.json"
    click.echo(f"\nSaved to: {output}")


@rollup.command("worf-parenting")
@click.pass_context
def worf_parenting(ctx):
    """Rollup Worf parenting failures. Worst dad in the quadrant."""
    workspace = ctx.obj["workspace"]
    fn = ROLLUPS["worf-parenting"]

    click.echo("Rolling up Worf's parenting failures...")
    summary = fn(workspace)

    if "error" in summary:
        click.echo(f"Error: {summary['error']}")
        return

    click.echo(f"Episodes analyzed: {summary['total_episodes_analyzed']}")
    click.echo(f"Episodes with parenting fails: {summary['episodes_with_parenting_fails']}")
    click.echo(f"Total moments: {summary['total_moments']}")

    click.echo(f"\nBy series:")
    for s, data in summary["by_series"].items():
        click.echo(f"  {s}: {data['total_moments']} moments in {data['episodes_with_fails']}/{data['episodes_analyzed']} episodes")

    click.echo(f"\nBy fail type:")
    for t, count in summary["by_fail_type"].items():
        click.echo(f"  {t}: {count}")

    click.echo(f"\nBy severity:")
    for sev, count in summary["by_severity"].items():
        click.echo(f"  {sev}: {count}")

    click.echo(f"\nTop justifications:")
    for just, count in list(summary["top_justifications"].items())[:10]:
        click.echo(f"  {just}: {count}")

    if summary["devastating_moments"]:
        click.echo(f"\nDevastating moments ({len(summary['devastating_moments'])}):")
        for m in summary["devastating_moments"][:5]:
            click.echo(f"  - {m['title']}: {m['description'][:60]}...")

    output = workspace / "rollups" / "worf-parenting.json"
    click.echo(f"\nSaved to: {output}")
