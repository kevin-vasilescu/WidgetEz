"""Command line interface for droplet-api."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from droplet_api import __version__
from droplet_api.validator import validate


def _validate_file(path: Path) -> int:
    try:
        spec = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {path.name}: {exc}", file=sys.stderr)
        return 1
    errors = validate(spec)
    for error in errors:
        print(f"{error.code} {error.path}: {error.message}")
    if errors:
        return 1
    print("valid")
    return 0


def _serve(host: str, port: int, choice: str) -> int:
    import uvicorn

    from droplet_api.providers import ProviderError, make_provider
    from droplet_api.server import create_app

    try:
        provider = make_provider(choice)
    except ProviderError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    uvicorn.run(create_app(provider), host=host, port=port, log_level="warning")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Run the CLI and return the exit code (0 ok, 1 data error, 2 usage error)."""
    parser = argparse.ArgumentParser(prog="droplet-api")
    parser.add_argument("--version", action="version", version=f"droplet-api {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    serve = sub.add_parser("serve", help="run the HTTP API")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8787)
    serve.add_argument("--provider", choices=["auto", "mock", "claude"], default="auto")
    check = sub.add_parser("validate", help="validate a widget spec file")
    check.add_argument("file", type=Path)
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 2
    if args.command == "serve":
        return _serve(args.host, args.port, args.provider)
    return _validate_file(args.file)
