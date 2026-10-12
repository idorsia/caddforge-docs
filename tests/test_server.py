"""Local serving, browser launch, and cleanup of installed documentation."""

from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
import socket
from threading import Thread
from types import SimpleNamespace
from urllib.error import HTTPError
from urllib.request import urlopen
import webbrowser

import pytest

from caddforge_docs import server


@pytest.fixture
def site(tmp_path: Path) -> Path:
    """Represent the files needed for normal navigation and search."""
    root = tmp_path / "installed" / "site"
    for name, content in {
        "index.html": "<html>Installed documentation</html>",
        "core/cli/index.html": "CLI documentation",
        "assets/app.js": "console.log('docs')",
        "assets/style.css": "body {color: black}",
        "search/search_index.json": '{"docs": []}',
    }.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return root


@contextmanager
def running(site: Path, host: str = "127.0.0.1"):
    """Serve a fixture using the real HTTP implementation."""
    with server.create_server(site, host, 0) as http:
        worker = Thread(target=http.serve_forever, daemon=True)
        worker.start()
        try:
            yield http
        finally:
            http.shutdown()
            worker.join(timeout=5)
            assert not worker.is_alive()


@pytest.mark.parametrize("host", ["127.0.0.1", "localhost", "0.0.0.0"])
def test_site_assets_work_outside_checkout(site, tmp_path, monkeypatch, host) -> None:
    unrelated = tmp_path / "unrelated"
    unrelated.mkdir()
    monkeypatch.chdir(unrelated)
    with running(site, host) as http:
        url = server.browser_url(http)
        for resource in ["", "core/cli/", "assets/app.js", "assets/style.css", "search/search_index.json"]:
            with urlopen(url + resource, timeout=5) as response:
                assert response.status == 200
                assert response.read()
        # No browsing of package directories or files from the working directory.
        (unrelated / "private.txt").write_text("unrelated")
        for resource in ["assets/", "private.txt", "../private.txt"]:
            with pytest.raises(HTTPError) as error:
                urlopen(url + resource, timeout=5)
            assert error.value.code == 404
    assert Path.cwd() == unrelated


@pytest.mark.parametrize(
    "address, expected",
    [
        (("0.0.0.0", 8001), "http://127.0.0.1:8001/"),
        (("127.0.0.1", 8001), "http://127.0.0.1:8001/"),
        (("::", 8001, 0, 0), "http://[::1]:8001/"),
        (("::1", 8001, 0, 0), "http://[::1]:8001/"),
        (("fe80::1%eth0", 8001, 0, 0), "http://[fe80::1%25eth0]:8001/"),
        (("fe80::1", 8001, 0, 7), "http://[fe80::1%257]:8001/"),
    ],
)
def test_browser_urls_are_connectable(address, expected) -> None:
    assert server.browser_url(SimpleNamespace(server_address=address)) == expected


def test_ipv6_binding(site) -> None:
    if not socket.has_ipv6:
        pytest.skip("IPv6 is unavailable")
    try:
        http = server.create_server(site, "::1", 0)
    except OSError as exc:
        if exc.errno in (97, 99):
            pytest.skip("IPv6 loopback is unavailable")
        raise
    with http:
        assert http.address_family == socket.AF_INET6
        assert server.browser_url(http).startswith("http://[::1]:")


def test_unavailable_port_is_reported(site) -> None:
    with server.create_server(site, "127.0.0.1", 0) as occupied:
        with pytest.raises(OSError):
            server.create_server(site, "127.0.0.1", occupied.server_port)


def test_empty_host_is_rejected_before_binding(site) -> None:
    with pytest.raises(ValueError, match="--host"):
        server.create_server(site, " ", 0)


@pytest.mark.parametrize("no_browser", [False, True])
def test_browser_launch_after_ready_and_ctrl_c_cleanup(site, monkeypatch, no_browser) -> None:
    opened = []
    servers = []
    original = server.create_server

    def create(*args):
        http = original(*args)
        servers.append(http)
        return http

    def browser(url: str, *, new: int) -> bool:
        with urlopen(url, timeout=5) as response:
            assert response.status == 200
        opened.append((url, new))
        return True

    def interrupt(thread: Thread) -> None:
        assert thread.is_alive()
        raise KeyboardInterrupt

    monkeypatch.setattr(server, "create_server", create)
    monkeypatch.setattr(server.webbrowser, "open", browser)
    monkeypatch.setattr(server, "_wait_for_server", interrupt)
    messages = []
    server.serve_documentation(site, host="127.0.0.1", port=0,
                               open_browser=not no_browser, emit=messages.append)
    assert len(opened) == (0 if no_browser else 1)
    assert servers[0].socket.fileno() == -1
    assert any("Ctrl+C" in message for message in messages)
    assert messages[-1] == "Documentation server stopped."


@pytest.mark.parametrize("fault", ["false", "exception"])
def test_browser_failure_keeps_server_available(site, monkeypatch, fault) -> None:
    def browser(*args, **kwargs) -> bool:
        if fault == "exception":
            raise webbrowser.Error("no browser")
        return False

    messages = []

    def interrupt(thread: Thread) -> None:
        url = next(message.removeprefix("Documentation: ") for message in messages
                   if message.startswith("Documentation: "))
        with urlopen(url, timeout=5) as response:
            assert response.status == 200
        raise KeyboardInterrupt

    monkeypatch.setattr(server.webbrowser, "open", browser)
    monkeypatch.setattr(server, "_wait_for_server", interrupt)
    server.serve_documentation(site, host="127.0.0.1", port=0, emit=messages.append)
    assert any("Open http://" in message and "manually" in message for message in messages)


def test_site_lookup_uses_package_location_and_explains_missing_assets(tmp_path, monkeypatch) -> None:
    module = tmp_path / "package" / "server.py"
    monkeypatch.setattr(server, "__file__", str(module))
    with pytest.raises(RuntimeError, match="Reinstall caddforge-docs"):
        server.site_directory()
    index = module.parent / "site" / "index.html"
    index.parent.mkdir(parents=True)
    index.write_text("docs")
    assert server.site_directory() == index.parent
