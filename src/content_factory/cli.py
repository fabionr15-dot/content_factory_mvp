from __future__ import annotations

from pathlib import Path

import typer

from content_factory.pipeline.batch import run_batch
from content_factory.pipeline.run import run_pipeline

app = typer.Typer(no_args_is_help=True)


@app.command("run")
def run_cmd(
    profile: Path = typer.Option(..., exists=True, readable=True, dir_okay=False, help="Single client profile json"),
    out: Path = typer.Option(Path("out"), dir_okay=True, file_okay=False),
    run_id: str | None = typer.Option(None, help="Optional fixed run id for deterministic runs"),
) -> None:
    """
    Run a single content generation pipeline for one client profile.
    """
    result = run_pipeline(profile_path=profile, out_root=out, run_id_override=run_id)
    typer.echo(str(result.output_dir))


@app.command("batch")
def batch_cmd(
    profiles_dir: Path = typer.Option(..., exists=True, readable=True, file_okay=False, dir_okay=True),
    out: Path = typer.Option(Path("out"), dir_okay=True, file_okay=False),
    run_id: str | None = typer.Option(None, help="Optional fixed run id for deterministic runs"),
) -> None:
    """
    Run pipelines for all *.json profiles in a directory.
    """
    results = run_batch(profiles_dir=profiles_dir, out_root=out, run_id_override=run_id)

    ok = [r for r in results if r.ok]
    bad = [r for r in results if not r.ok]

    typer.echo(f"Batch completed. ok={len(ok)} failed={len(bad)}")
    for r in ok:
        typer.echo(f"OK  {r.profile_path.name} -> {r.output_dir}")
    for r in bad:
        typer.echo(f"ERR {r.profile_path.name} -> {r.error}")


if __name__ == "__main__":
    app()
