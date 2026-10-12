"""Require tutorial runtimes explicitly when performing release validation."""

import pytest


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--require-examples", action="store_true", default=False,
        help="Fail instead of skipping if the public tutorial runtimes are unavailable",
    )
