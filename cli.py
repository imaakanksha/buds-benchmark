"""buds-benchmark CLI — Find your perfect earbuds from the command line."""

from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box

from src.loader import load_all_products, load_product, load_profile
from src.models import UserProfile
from src.scorer import Scorer
from src.recommender import Recommender
from src.report_generator import generate_report

app = typer.Typer(
    name="buds",
    help="🎧 buds-benchmark — Data-driven earbuds comparison for India",
    add_completion=False,
)
console = Console()


@app.command()
def recommend(
    budget: int = typer.Option(4000, "--budget", "-b", help="Maximum budget in INR"),
    phone: str = typer.Option("any", "--phone", "-p", help="Phone brand (samsung, iphone, oneplus, pixel)"),
    profile: str = typer.Option("balanced", "--profile", "-pr", help="Scoring profile name"),
    top: int = typer.Option(5, "--top", "-n", help="Number of recommendations"),
):
    """🔍 Get personalized earbud recommendations."""
    products = load_all_products()
    if not products:
        console.print("[red]No products found in data/products/. Add some YAML files first.[/red]")
        raise typer.Exit(1)

    try:
        user_profile = load_profile(profile)
    except FileNotFoundError:
        user_profile = UserProfile(name=profile, phone=phone if phone != "any" else None, budget=budget)

    if phone != "any":
        user_profile.phone = phone
    user_profile.budget = budget

    rec = Recommender(profile=user_profile, budget=budget, phone=phone if phone != "any" else None)
    results = rec.recommend(products, top_n=top)

    if not results:
        console.print(f"[yellow]No earbuds found under ₹{budget:,}.[/yellow]")
        raise typer.Exit(0)

    # Display results
    table = Table(
        title=f"🎧 Best Earbuds Under ₹{budget:,}" + (f" for {phone.title()}" if phone != "any" else ""),
        box=box.ROUNDED,
        show_lines=True,
    )
    table.add_column("Rank", style="bold", justify="center", width=6)
    table.add_column("Model", style="cyan bold", min_width=25)
    table.add_column("Price", style="green", justify="right")
    table.add_column("Score", style="yellow bold", justify="center")
    table.add_column("ANC", justify="center")
    table.add_column("Battery", justify="center")
    table.add_column("Codec on Phone", justify="center")

    medals = {1: "🥇", 2: "🥈", 3: "🥉"}

    for sp in results:
        p = sp.product
        codec = p.get_codec_for_phone(phone) if phone != "any" else "/".join(p.audio.codecs[:2])
        hi_res = "✅" if (phone != "any" and p.hi_res_on_phone(phone)) else ""

        table.add_row(
            medals.get(sp.rank, str(sp.rank)),
            p.name,
            f"₹{p.best_price:,}",
            f"{sp.weighted_score}",
            f"{p.anc.depth_db or '—'}dB",
            f"{p.battery.total_hours}h",
            f"{codec} {hi_res}",
        )

    console.print()
    console.print(table)
    console.print()

    # Winner panel
    winner = results[0]
    console.print(Panel(
        f"[bold green]{winner.product.name}[/bold green] at "
        f"[bold]₹{winner.product.best_price:,}[/bold] on {winner.product.best_platform}\n\n"
        f"Score: [bold yellow]{winner.weighted_score}[/bold yellow] · "
        f"ANC: {winner.product.anc.depth_db or '—'}dB · "
        f"Battery: {winner.product.battery.total_hours}hrs · "
        f"BT {winner.product.connectivity.bluetooth_version}",
        title="🏆 Top Pick",
        border_style="green",
    ))


@app.command()
def compare(
    product_a: str = typer.Argument(..., help="First product ID (e.g., cmf-buds-pro-2)"),
    product_b: str = typer.Argument(..., help="Second product ID (e.g., realme-buds-t500-pro)"),
    phone: str = typer.Option("any", "--phone", "-p", help="Phone brand for codec check"),
):
    """⚔️ Compare two earbuds head-to-head."""
    try:
        pa = load_product(product_a)
        pb = load_product(product_b)
    except FileNotFoundError as e:
        console.print(f"[red]{e}[/red]")
        raise typer.Exit(1)

    profile = UserProfile(name="compare", phone=phone if phone != "any" else None)
    rec = Recommender(profile=profile)
    result = rec.compare(pa, pb)

    table = Table(
        title=f"⚔️ {pa.name} vs {pb.name}",
        box=box.ROUNDED,
        show_lines=True,
    )
    table.add_column("Parameter", style="bold", min_width=20)
    table.add_column(pa.name, justify="center", min_width=12)
    table.add_column(pb.name, justify="center", min_width=12)
    table.add_column("Winner", justify="center", min_width=12)

    for param, data in result["breakdown"].items():
        sa = data[pa.name]
        sb = data[pb.name]
        winner = data["winner"]
        winner_style = "green bold" if winner == pa.name else "blue bold"

        table.add_row(
            param.replace("_", " ").title(),
            f"{'█' * int(sa)}{'░' * (10 - int(sa))} {sa}",
            f"{'█' * int(sb)}{'░' * (10 - int(sb))} {sb}",
            f"[{winner_style}]{winner}[/{winner_style}]" if data["diff"] > 0 else "Tie",
        )

    # Total row
    table.add_row(
        "[bold]TOTAL[/bold]",
        f"[bold yellow]{result['scores'][pa.name]}[/bold yellow]",
        f"[bold yellow]{result['scores'][pb.name]}[/bold yellow]",
        f"[bold green]🏆 {result['winner']}[/bold green]",
        style="on grey15",
    )

    console.print()
    console.print(table)
    console.print()
    console.print(f"  Margin: [bold]{result['margin']:.1f}[/bold] points")
    console.print()


@app.command(name="list")
def list_products():
    """📋 List all products in the database."""
    products = load_all_products()
    if not products:
        console.print("[yellow]No products found.[/yellow]")
        raise typer.Exit(0)

    table = Table(title="📋 Product Database", box=box.SIMPLE_HEAVY)
    table.add_column("ID", style="dim")
    table.add_column("Name", style="cyan bold")
    table.add_column("Brand")
    table.add_column("Best Price", style="green", justify="right")
    table.add_column("ANC", justify="center")
    table.add_column("Battery", justify="center")
    table.add_column("Launched")

    for p in products:
        table.add_row(
            p.id,
            p.name,
            p.brand,
            f"₹{p.best_price:,}",
            f"{p.anc.depth_db or '—'}dB",
            f"{p.battery.total_hours}h",
            p.launched,
        )

    console.print(table)
    console.print(f"\n  Total: [bold]{len(products)}[/bold] products")


@app.command()
def report(
    budget: int = typer.Option(4000, "--budget", "-b"),
    phone: str = typer.Option("any", "--phone", "-p"),
    profile: str = typer.Option("balanced", "--profile", "-pr"),
    output: str = typer.Option(None, "--output", "-o", help="Output markdown file path"),
):
    """📄 Generate a full markdown comparison report."""
    products = load_all_products()

    try:
        user_profile = load_profile(profile)
    except FileNotFoundError:
        user_profile = UserProfile(name=profile, phone=phone if phone != "any" else None, budget=budget)

    if phone != "any":
        user_profile.phone = phone
    user_profile.budget = budget

    rec = Recommender(profile=user_profile, budget=budget, phone=phone if phone != "any" else None)
    results = rec.recommend(products, top_n=10)

    title = f"Best Earbuds Under ₹{budget:,} in India"
    if phone != "any":
        title += f" for {phone.title()}"

    md = generate_report(results, user_profile, title=title)

    if output:
        out_path = Path(output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(md, encoding="utf-8")
        console.print(f"[green]Report saved to {output}[/green]")
    else:
        console.print(md)


if __name__ == "__main__":
    app()
