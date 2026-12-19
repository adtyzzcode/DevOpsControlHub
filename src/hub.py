import subprocess
import sys
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table

console = Console()
PROJECTS_ROOT = Path.home() / "Projects"


def find_ps_entrypoint(project_dir: Path, candidates: list[str], extra_args: list[str] | None = None) -> list[str]:
    extra_args = extra_args or []
    for name in candidates:
        if (project_dir / name).exists():
            return ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", f".\\{name}", *extra_args]
    ps_files = sorted(p.name for p in project_dir.glob("*.ps1") if not p.name.lower().endswith(".tests.ps1"))
    if ps_files:
        return ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", f".\\{ps_files[0]}", *extra_args]
    return ["powershell", "-NoProfile", "-Command", "Write-Output 'No .ps1 entrypoint found'"]


MODULES = {
    "1": {
        "name": "WinAuditCLI",
        "stack": "PowerShell 5.1 / CIM / Pester",
        "desc": "System health & Windows security baseline auditor",
        "path": PROJECTS_ROOT / "WinAuditCLI",
        "cmd": ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", "Import-Module .\\WinAuditCLI.psd1 -Force; Invoke-WinAudit"],
    },
    "2": {
        "name": "PyPS-ETL",
        "stack": "PowerShell + Python + Pydantic + SQLite/TiDB",
        "desc": "Cross-language BMKG earthquake ETL pipeline & quality gate",
        "path": PROJECTS_ROOT / "PyPS-ETL",
        "cmd": find_ps_entrypoint(PROJECTS_ROOT / "PyPS-ETL", ["Run-Pipeline.ps1", "Invoke-Pipeline.ps1", "Start-ETL.ps1"]),
    },
    "3": {
        "name": "WinDev-Bootstrap",
        "stack": "PowerShell + Winget JSON Manifest (IaC)",
        "desc": "Idempotent developer workstation provisioner (-DryRun)",
        "path": PROJECTS_ROOT / "WinDev-Bootstrap",
        "cmd": find_ps_entrypoint(PROJECTS_ROOT / "WinDev-Bootstrap", ["Invoke-Bootstrap.ps1", "Bootstrap.ps1", "Install-DevEnv.ps1"], ["-DryRun"]),
    },
    "4": {
        "name": "APISentinel",
        "stack": "Python + Pydantic + SSL + Rich",
        "desc": "Synthetic API health, TLS expiry & JSON contract auditor",
        "path": PROJECTS_ROOT / "APISentinel",
        "cmd": ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ".\\Invoke-APISentinel.ps1"],
    },
    "5": {
        "name": "InfraDriftGuard",
        "stack": "Go (Golang) + WSL2 + PowerShell",
        "desc": "FinOps cloud cost & database schema drift auditor",
        "path": PROJECTS_ROOT / "InfraDriftGuard",
        "cmd": ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ".\\Invoke-InfraDriftGuard.ps1"],
    },
}


def render_menu() -> None:
    console.clear()
    console.print(
        Panel.fit(
            "[bold cyan]DevOpsControlHub[/bold cyan] — Unified Multi-Stack Portfolio Control Center\n"
            "[dim]Author: Yusuf Aditya Pratama (@adtyzzcode) | PowerShell • Python • Go • SQL[/dim]",
            border_style="cyan",
        )
    )
    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Key", justify="center", width=5)
    table.add_column("Module", style="bold cyan", width=18)
    table.add_column("Tech Stack", style="green", width=34)
    table.add_column("Capability", width=46)
    table.add_column("Local Status", justify="center", width=14)

    for key, mod in MODULES.items():
        exists = "[green]READY[/green]" if mod["path"].exists() else "[red]MISSING[/red]"
        table.add_row(key, mod["name"], mod["stack"], mod["desc"], exists)

    table.add_row("A", "Run All Audits", "Full Suite", "Execute all 5 modules sequentially", "[bold yellow]BATCH[/bold yellow]")
    table.add_row("Q", "Quit", "-", "Exit DevOpsControlHub", "-")
    console.print(table)


def run_module(key: str) -> int:
    mod = MODULES[key]
    console.rule(f"[bold yellow]Running {mod['name']}[/bold yellow]")
    if not mod["path"].exists():
        console.print(f"[bold red]Directory not found:[/bold red] {mod['path']}")
        return 1
    proc = subprocess.run(mod["cmd"], cwd=str(mod["path"]))
    status = "[bold green]SUCCESS[/bold green]" if proc.returncode == 0 else f"[bold yellow]EXIT {proc.returncode}[/bold yellow]"
    console.print(f"\nModule [cyan]{mod['name']}[/cyan] finished with status: {status}")
    return proc.returncode


def main() -> int:
    if "--batch" in sys.argv:
        for k in MODULES:
            run_module(k)
        return 0

    while True:
        render_menu()
        choice = Prompt.ask("\nSelect module to execute", choices=["1", "2", "3", "4", "5", "a", "A", "q", "Q"], default="1").upper()
        if choice == "Q":
            console.print("[cyan]Exiting DevOpsControlHub. Keep building![/cyan]")
            return 0
        elif choice == "A":
            for k in MODULES:
                run_module(k)
        else:
            run_module(choice)
        Prompt.ask("\nPress [bold]Enter[/bold] to return to dashboard")


if __name__ == "__main__":
    sys.exit(main())
