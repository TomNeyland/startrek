"""Download commands."""

import click

from ..crawler import SERIES, download_all_transcripts


@click.group()
@click.pass_context
def download(ctx):
    """Download transcripts from chakoteya.net."""
    pass


def make_series_command(series_key: str):
    """Create a download command for a series."""
    series = SERIES[series_key]

    @download.command(name=series_key)
    @click.pass_context
    def cmd(ctx):
        workspace = ctx.obj["workspace"]
        output_dir = workspace / "transcripts" / series_key

        click.echo(f"Downloading {series.name} transcripts to {output_dir}")

        def progress(ep_num: str, current: int, total: int):
            click.echo(f"[{current}/{total}] {ep_num}")

        download_all_transcripts(series, output_dir, progress_callback=progress)
        click.echo("Done!")

    cmd.__doc__ = f"Download {series.name} transcripts."
    return cmd


# Register series commands
for key in SERIES:
    make_series_command(key)


@download.command("all")
@click.pass_context
def download_all(ctx):
    """Download all series."""
    for key in SERIES:
        ctx.invoke(download.commands[key])
