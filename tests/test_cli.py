"""Command options and actionable startup errors."""

from __future__ import annotations

from pathlib import Path
import socket

import pytest
import typer
from typer.testing import CliRunner

from caddforge_docs import cli


@pytest.fixture
def app() -> typer.Typer:
    """Place the docs handler in the same group shape used by core."""
    result = typer.Typer()

    @result.callback()
    def root() -> None:
        pass

    result.command(name="docs")(cli.docs)
    return result


@pytest.mark.parametrize(
    "options, host, port, browser",
    [([], "127.0.0.1", 0, True),
     (["--host", "0.0.0.0", "--port", "8001", "--no-browser"], "0.0.0.0", 8001, False),
     (["--host", "localhost"], "localhost", 0, True),
     (["--host", "::1"], "::1", 0, True)],
)
def test_command_forwards_options(app, monkeypatch, options, host, port, browser) -> None:
    calls = []
    site = Path("/installed/docs/site")
    monkeypatch.setattr(cli, "site_directory", lambda: site)
    monkeypatch.setattr(cli, "serve_documentation", lambda *args, **kwargs: calls.append((args, kwargs)))
    assert CliRunner().invoke(app, ["docs", *options]).exit_code == 0
    assert calls == [((site,), {"host": host, "port": port, "open_browser": browser})]


@pytest.mark.parametrize("port", ["-1", "65536", "not-a-port"])
def test_invalid_port_is_a_usage_error(app, port) -> None:
    result = CliRunner().invoke(app, ["docs", "--port", port])
    assert result.exit_code == 2
    assert "--port" in result.output


@pytest.mark.parametrize("fault", [RuntimeError("missing site"), OSError("port in use"),
                                    socket.gaierror("unresolvable host"), ValueError("empty host")])
def test_startup_errors_have_no_traceback(app, monkeypatch, fault) -> None:
    monkeypatch.setattr(cli, "site_directory", lambda: Path("/installed/docs/site"))

    def fail(*args, **kwargs) -> None:
        raise fault

    monkeypatch.setattr(cli, "serve_documentation", fail)
    result = CliRunner().invoke(app, ["docs"])
    assert result.exit_code == 1
    assert f"Could not open documentation: {fault}" in result.output
    assert "Traceback" not in result.output
