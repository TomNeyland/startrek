"""CLI entry point and command registration."""

from pathlib import Path

import click

from . import download, extract, rollup


@click.group()
@click.option(
    "--workspace",
    type=click.Path(path_type=Path),
    default=Path("./workspace"),
    help="Workspace directory (default: ./workspace)",
)
@click.pass_context
def main(ctx, workspace: Path):
    """Star Trek transcript tools."""
    ctx.ensure_object(dict)
    ctx.obj["workspace"] = workspace


# Register command groups
main.add_command(download.download)
main.add_command(extract.extract)
main.add_command(rollup.rollup)
