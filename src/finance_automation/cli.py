from .pipelines.amex import AmexProcessPipeline
from .pipelines.base import BasePipeline
from .pipelines.chase import ChaseProcessPipeline
from .pipelines.c1 import C1ProcessPipeline
import typer
from pathlib import Path
import datetime as dt
from rich.console import Console
from typing import List, Type, Optional
import pandas as pd

console = Console()

app = typer.Typer(
    help="A simple python CLI for normalizing financial data from multiple banks into a single CSV file."
)


@app.command(name="amex")
def process_amex(
    path: Path = typer.Option(..., help="The path to the Amex CSV file")
) -> None:
    df = AmexProcessPipeline.from_csv(path)
    console.log(f"Processed {len(df)} rows from [cyan]{path}[/cyan]")
    print(df.head())


@app.command(name="c1")
def process_c1(
    path: Path = typer.Option(..., help="The path to the Capital One CSV file")
) -> None:
    df = C1ProcessPipeline.from_csv(path)
    console.log(f"Processed {len(df)} rows from [cyan]{path}[/cyan]")
    print(df.head())


@app.command(name="chase")
def process_chase(
    path: Path = typer.Option(..., help="The path to the Chase CSV file"),
    output: Optional[Path] = typer.Option(
        None,
        "--output",
        "-o",
        help="Optional file or directory to save processed CSV.",
    ),
) -> None:
    df = ChaseProcessPipeline.from_csv(path)
    console.log(f"Processed {len(df)} rows from [cyan]{path}[/cyan]")

    if output:
        output_expanded = output.expanduser().resolve()
        if output_expanded.is_dir():
            filename = f"chase_{dt.datetime.now():%Y-%m-%d_%H-%M-%S}.csv"
            output_path = output_expanded / filename
        else:
            output_path = output_expanded

        df.to_csv(output_path, index=False)
        console.print(
            f"[bold green]✅ Saved {len(df)} rows to {output_path}[/bold green]"
        )
    else:
        console.print(
            "[yellow]No output path provided — displaying first 5 rows.[/yellow]"
        )

    console.print(df.head())


@app.command(name="merge")
def process_all(
    amex_paths: List[Path] = typer.Option(
        None, "--amex", "-a", help="The path to the Amex CSV file"
    ),
    c1_paths: List[Path] = typer.Option(
        None, "--c1", "-c", help="The path to the Capital One CSV file"
    ),
    chase_paths: List[Path] = typer.Option(
        None,
        "--chase",
        "-ch",
        help="The path to the Chase CSV file",
    ),
    output: Optional[Path] = typer.Option(
        None,
        "--output",
        "-o",
        help="Optional file or directory to save merged CSV.",
    ),
    sort: bool = typer.Option(
        False,
        "--sort",
        "-s",
        help="Sort the merged CSV by date.",
    ),
) -> None:
    if not any([amex_paths, c1_paths, chase_paths]):
        console.print("[bold red]Error:[/bold red] No CSV files specified.")
        console.print(
            "Please provide at least one of the following options:\n"
            "  • [cyan]--amex[/cyan] / [cyan]-a[/cyan]\n"
            "  • [cyan]--c1[/cyan] / [cyan]-c[/cyan]\n"
            "  • [cyan]--chase[/cyan] / [cyan]-ch[/cyan]"
        )
        raise typer.Exit(code=1)

    # Accumulator
    merged_dfs: List[pd.DataFrame] = []

    def process_and_accumulate(
        paths: List[Path], pipeline_cls: Type[BasePipeline]
    ) -> None:
        for path in paths:
            df = pipeline_cls.from_csv(path)
            merged_dfs.append(df)
            console.print(
                f"Processed {len(df)} rows from {pipeline_cls.bank} on [cyan]{path}[/cyan]"
            )

    process_and_accumulate(amex_paths, AmexProcessPipeline)
    process_and_accumulate(c1_paths, C1ProcessPipeline)
    process_and_accumulate(chase_paths, ChaseProcessPipeline)

    merged_df = pd.concat(merged_dfs)
    if output:
        output_expanded = output.expanduser().resolve()
        if output_expanded.is_dir():
            filename = f"merged_{dt.datetime.now():%Y-%m-%d_%H-%M-%S}.csv"
            output_path = output_expanded / filename
        else:
            output_path = output_expanded

        if sort:
            merged_df = merged_df.sort_values(by="date")
            console.print(
                f"[bold green]✅ Sorted {len(merged_df)} rows by date.[/bold green]"
            )

        merged_df.to_csv(output_path, index=False)
        console.print(
            f"[bold green]✅ Saved {len(merged_df)} rows to {output_path}[/bold green]"
        )
    else:
        console.print(
            "[yellow]No output path provided — displaying first 5 rows.[/yellow]"
        )
        console.print(merged_df.head())
