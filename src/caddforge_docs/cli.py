"""The optional ``caddforge docs`` command."""

from __future__ import annotations

import typer

from .server import serve_documentation, site_directory


def docs(
    host: str = typer.Option("127.0.0.1", "--host", help="Hostname or IP address to bind."),
    port: int = typer.Option(0, "--port", min=0, max=65535, help="Port; 0 selects a free port."),
    no_browser: bool = typer.Option(False, "--no-browser", help="Serve without opening a browser."),
) -> None:
    """Open the installed documentation and serve it until Ctrl+C."""
    try:
        serve_documentation(site_directory(), host=host, port=port, open_browser=not no_browser)
    except (OSError, RuntimeError, ValueError) as exc:
        typer.echo(f"Could not open documentation: {exc}", err=True)
        raise typer.Exit(code=1) from exc
