#!/usr/bin/env python3
"""Smoke test for mcp_client._is_destructive (GitHub issue #318).

Requires mcp + pydantic (the script's declared deps — installed in the sandbox
image). Run: python3 test_mcp_client_destructive.py  (or uv run --script)
"""
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

from mcp.types import Tool


def load_module():
    path = Path(__file__).with_name("mcp_client.py")
    spec = importlib.util.spec_from_file_location("mcp_client", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    f = load_module()._is_destructive

    # 1. No annotations -> fail safe (destructive), per MCP spec default.
    assert f(Tool(name="delete_file", inputSchema={"type": "object"})) is True

    # 2. mcp <2.0 camelCase fields.
    ann = {"destructiveHint": True, "readOnlyHint": False}
    assert f(Tool.model_validate({
        "name": "delete_file", "inputSchema": {"type": "object"},
        "annotations": ann})) is True
    ann_safe = {"destructiveHint": False, "readOnlyHint": True}
    assert f(Tool.model_validate({
        "name": "read_file", "inputSchema": {"type": "object"},
        "annotations": ann_safe})) is False

    # 3. mcp >=2.0 snake_case fields (duck-typed; pin in repo is 1.29).
    assert f(SimpleNamespace(annotations=SimpleNamespace(
        destructive_hint=True, read_only_hint=False))) is True
    assert f(SimpleNamespace(annotations=SimpleNamespace(
        destructive_hint=False, read_only_hint=True))) is False

    # 4. readOnlyHint=False alone -> destructive.
    assert f(SimpleNamespace(annotations=SimpleNamespace(
        read_only_hint=False))) is True

    # 5. Hints unset entirely -> fail safe destructive.
    assert f(SimpleNamespace(annotations=SimpleNamespace())) is True

    print("ok: all _is_destructive assertions passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())