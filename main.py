import typer
from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt, Confirm
from rich.panel import Panel
from pathlib import Path
from datetime import datetime
import dspy

from projects import (
    Project, ProjectManager, ProjectType, Cadence, 
    ProjectStatus
)

app = typer.Typer()
console = Console()

DEFAULT_PROJECTS_FILE = Path.home() / ".vibe_projects.json"


def get_project_manager(projects_file: Path = DEFAULT_PROJECTS_FILE) -> ProjectManager:
    """Get project manager instance."""
    return ProjectManager(projects_file)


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


@app.command()
def nudge(
    projects_file: Path = typer.Option(
        DEFAULT_PROJECTS_FILE,
        help="Path to projects JSON file"
    ),
    interactive: bool = typer.Option(
        True,
        help="Ask questions before suggesting"
    )
):
    """
    Get nudged on what to work on next based on your projects.
    """
    pm = get_project_manager(projects_file)
    projects = pm.load_projects()
    
    if not projects:
        console.print("[yellow]No projects found. Use 'vibe add' to create projects.[/yellow]")
        return
    
    # Show welcome message
    console.print("\n[bold cyan]🧠 Knowledge Work Nudger[/bold cyan]")
    console.print(f"[dim]Good morning! Let's figure out what to work on.[/dim]\n")
    
    # Interactive questions
    if interactive:
        console.print("[bold]Quick check-in:[/bold]")
        
        # Ask about daily commitments
        daily_projects = [p for p in projects if p.cadence == Cadence.DAILY and p.status == ProjectStatus.ACTIVE]
        if daily_projects:
            for project in daily_projects:
                did_work = Confirm.ask(f"  Did you work on '{project.name}' today?")
                if did_work:
                    pm.mark_worked(project.name)
        
        # Ask about energy level
        console.print("\n[bold]How's your energy?[/bold]")
        energy = Prompt.ask(
            "  Choose your current state",
            choices=["focused", "exploratory", "low-energy"],
            default="focused"
        )
        
        # Ask about time available
        time_available = Prompt.ask(
            "\n[bold]How much time do you have?[/bold]",
            choices=["short", "medium", "long"],
            default="medium"
        )
        
        console.print()
    
    # Get sorted projects by urgency
    sorted_projects = pm.get_sorted_projects()
    
    if not sorted_projects:
        console.print("[yellow]All projects are paused or completed![/yellow]")
        return
    
    # Show top recommendations
    console.print("[bold green]📌 Recommended next actions:[/bold green]\n")
    
    # Separate by type
    study_projects = [p for p in sorted_projects if p.type == ProjectType.STUDY]
    create_projects = [p for p in sorted_projects if p.type == ProjectType.CREATE]
    
    # Show top study project
    if study_projects:
        top_study = study_projects[0]
        days_since = top_study.days_since_last_work()
        days_text = f"{days_since} days ago" if days_since else "never"
        
        study_panel = Panel(
            f"[bold]{top_study.name}[/bold]\n"
            f"{top_study.description}\n\n"
            f"[dim]Last worked: {days_text}[/dim]\n"
            f"[dim]Cadence: {top_study.cadence.value}[/dim]\n"
            f"[dim]Priority: {'⭐' * top_study.priority}[/dim]" +
            (f"\n[dim]Notes: {top_study.notes}[/dim]" if top_study.notes else ""),
            title="📚 Study",
            border_style="blue"
        )
        console.print(study_panel)
    
    # Show top create project
    if create_projects:
        top_create = create_projects[0]
        days_since = top_create.days_since_last_work()
        days_text = f"{days_since} days ago" if days_since else "never"
        
        create_panel = Panel(
            f"[bold]{top_create.name}[/bold]\n"
            f"{top_create.description}\n\n"
            f"[dim]Last worked: {days_text}[/dim]\n"
            f"[dim]Cadence: {top_create.cadence.value}[/dim]\n"
            f"[dim]Priority: {'⭐' * top_create.priority}[/dim]" +
            (f"\n[dim]Notes: {top_create.notes}[/dim]" if top_create.notes else ""),
            title="🔨 Create",
            border_style="green"
        )
        console.print(create_panel)
    
    # Ask if they want to mark something as worked
    if interactive:
        console.print("\n[bold]Ready to work?[/bold]")
        mark_work = Confirm.ask("  Would you like to mark a project as worked on?", default=False)
        
        if mark_work:
            project_names = [p.name for p in sorted_projects]
            # Use simple input since Prompt.ask choices might be too long
            console.print("\nAvailable projects:")
            for i, name in enumerate(project_names[:10], 1):
                console.print(f"  {i}. {name}")
            
            choice = Prompt.ask("Enter project number or name")
            
            # Try to parse as number first
            try:
                idx = int(choice) - 1
                if 0 <= idx < len(project_names):
                    project_name = project_names[idx]
                else:
                    project_name = choice
            except ValueError:
                project_name = choice
            
            # Find matching project
            matching = [p for p in sorted_projects if p.name.lower() == project_name.lower() or p.name == project_name]
            if matching:
                pm.mark_worked(matching[0].name)
                console.print(f"\n[green]✓ Marked '{matching[0].name}' as worked on![/green]")
            else:
                console.print(f"\n[yellow]Could not find project: {project_name}[/yellow]")


@app.command()
def list(
    projects_file: Path = typer.Option(
        DEFAULT_PROJECTS_FILE,
        help="Path to projects JSON file"
    ),
    show_all: bool = typer.Option(
        False,
        "--all",
        help="Show all projects including paused and completed"
    )
):
    """
    List all projects.
    """
    pm = get_project_manager(projects_file)
    projects = pm.load_projects()
    
    if not projects:
        console.print("[yellow]No projects found.[/yellow]")
        return
    
    if not show_all:
        projects = [p for p in projects if p.status == ProjectStatus.ACTIVE]
    
    # Create table
    table = Table(title="Your Projects")
    table.add_column("Name", style="cyan")
    table.add_column("Type", style="magenta")
    table.add_column("Cadence", style="green")
    table.add_column("Priority", style="yellow")
    table.add_column("Last Worked", style="blue")
    table.add_column("Status", style="white")
    
    for project in projects:
        days_since = project.days_since_last_work()
        last_worked = f"{days_since}d ago" if days_since is not None else "never"
        if project.is_overdue():
            last_worked = f"[red]{last_worked} ⚠️[/red]"
        
        table.add_row(
            project.name,
            project.type.value,
            project.cadence.value,
            "⭐" * project.priority,
            last_worked,
            project.status.value
        )
    
    console.print(table)


@app.command()
def add(
    name: str = typer.Argument(..., help="Project name"),
    projects_file: Path = typer.Option(
        DEFAULT_PROJECTS_FILE,
        help="Path to projects JSON file"
    )
):
    """
    Add a new project interactively.
    """
    pm = get_project_manager(projects_file)
    
    console.print(f"\n[bold cyan]Adding new project: {name}[/bold cyan]\n")
    
    # Get project type
    project_type = Prompt.ask(
        "Project type",
        choices=["study", "create"],
        default="study"
    )
    
    # Get description
    description = Prompt.ask("Description")
    
    # Get cadence
    cadence = Prompt.ask(
        "How often should you work on this?",
        choices=["daily", "weekly", "biweekly", "monthly"],
        default="weekly"
    )
    
    # Get priority
    priority = int(Prompt.ask(
        "Priority (1=highest, 5=lowest)",
        choices=["1", "2", "3", "4", "5"],
        default="2"
    ))
    
    # Get notes
    notes = Prompt.ask("Notes (optional)", default="")
    
    # Create project
    project = Project(
        name=name,
        type=ProjectType(project_type),
        description=description,
        cadence=Cadence(cadence),
        priority=priority,
        notes=notes
    )
    
    pm.add_project(project)
    console.print(f"\n[green]✓ Added project: {name}[/green]")


@app.command()
def worked(
    name: str = typer.Argument(..., help="Project name"),
    projects_file: Path = typer.Option(
        DEFAULT_PROJECTS_FILE,
        help="Path to projects JSON file"
    )
):
    """
    Mark a project as worked on today.
    """
    pm = get_project_manager(projects_file)
    projects = pm.load_projects()
    
    # Find project
    matching = [p for p in projects if p.name.lower() == name.lower() or p.name == name]
    
    if not matching:
        console.print(f"[red]Project not found: {name}[/red]")
        return
    
    pm.mark_worked(matching[0].name)
    console.print(f"[green]✓ Marked '{matching[0].name}' as worked on today![/green]")


@app.command()
def status(
    name: str = typer.Argument(..., help="Project name"),
    new_status: str = typer.Argument(..., help="New status"),
    projects_file: Path = typer.Option(
        DEFAULT_PROJECTS_FILE,
        help="Path to projects JSON file"
    )
):
    """
    Change project status (active, paused, completed, archived).
    """
    pm = get_project_manager(projects_file)
    projects = pm.load_projects()
    
    # Find project
    matching = [p for p in projects if p.name.lower() == name.lower() or p.name == name]
    
    if not matching:
        console.print(f"[red]Project not found: {name}[/red]")
        return
    
    try:
        status_enum = ProjectStatus(new_status.lower())
        pm.update_project(matching[0].name, status=status_enum)
        console.print(f"[green]✓ Updated '{matching[0].name}' status to: {new_status}[/green]")
    except ValueError:
        console.print(f"[red]Invalid status. Use: active, paused, completed, or archived[/red]")


@app.command()
def init(
    projects_file: Path = typer.Option(
        DEFAULT_PROJECTS_FILE,
        help="Path to projects JSON file"
    )
):
    """
    Initialize with example projects.
    """
    if projects_file.exists():
        overwrite = Confirm.ask(
            f"[yellow]Projects file already exists at {projects_file}. Overwrite?[/yellow]",
            default=False
        )
        if not overwrite:
            console.print("[dim]Cancelled.[/dim]")
            return
    
    # Copy example file
    example_file = Path(__file__).parent / "projects.example.json"
    if example_file.exists():
        import shutil
        shutil.copy(example_file, projects_file)
        console.print(f"[green]✓ Initialized projects file at: {projects_file}[/green]")
        console.print("[dim]Run 'vibe list' to see your projects.[/dim]")
    else:
        console.print("[red]Example file not found.[/red]")


if __name__ == "__main__":
    app()
