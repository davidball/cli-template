import typer
from rich.console import Console
import dspy

app = typer.Typer()
console = Console()

@app.command()
def hello(name: str = "World"):
    """
    Say hello to someone.
    """
    console.print(f"[bold green]Hello[/bold green] [blue]{name}[/blue]!")

@app.command()
def info():
    """
    Show information about the CLI.
    """
    console.print(f"DSPy version: [cyan]{dspy.__version__}[/cyan]")
    console.print("Vibe coding baseline is ready.")

if __name__ == "__main__":
    app()
