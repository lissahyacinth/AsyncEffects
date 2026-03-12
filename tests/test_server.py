"""Tests for the AsyncEffects LSP server."""

import ast

from async_effects.server import (
    _fake_effect_for,
    _format_hover,
    _node_at_position,
)


# ---------------------------------------------------------------------------
# _node_at_position
# ---------------------------------------------------------------------------

SAMPLE = """\
import asyncio

async def greet():
    await asyncio.sleep(1)
"""


def test_node_at_await_keyword():
    # "await" starts at line 3 (0-based), col 4
    node = _node_at_position(SAMPLE, 3, 4)
    assert node is not None
    assert isinstance(node, ast.Await)


def test_node_at_async_def():
    # "async def greet" is line 2 (0-based), col 0
    node = _node_at_position(SAMPLE, 2, 0)
    assert node is not None
    assert isinstance(node, ast.AsyncFunctionDef)


def test_node_at_blank_line():
    node = _node_at_position(SAMPLE, 1, 0)
    assert node is None


def test_node_at_import():
    node = _node_at_position(SAMPLE, 0, 0)
    assert node is None


def test_node_at_empty_source():
    node = _node_at_position("", 0, 0)
    assert node is None


def test_node_past_end_of_await():
    # Hovering past the end of the await expression should not match
    src = "async def f():\n    x = await a() + 1\n"
    # "await a()" spans col 8..21, the "+ 1" at col 22+ should not match
    node = _node_at_position(src, 1, 22)
    assert node is None or not isinstance(node, ast.Await)


def test_two_awaits_same_line():
    # Should pick the correct await based on cursor position
    src = "async def f():\n    x = await a(); y = await b()\n"
    # First await starts at col 8
    node1 = _node_at_position(src, 1, 8)
    assert node1 is not None
    assert isinstance(node1, ast.Await)
    # Second await starts at col 23
    node2 = _node_at_position(src, 1, 23)
    assert node2 is not None
    assert isinstance(node2, ast.Await)
    # They should be different nodes
    assert node1.col_offset != node2.col_offset


def test_multiline_async_def():
    src = """\
async def long_signature(
    a: int,
    b: str,
) -> None:
    pass
"""
    # Hovering on line 1 (param line) should still find the async def
    node = _node_at_position(src, 1, 4)
    assert node is not None
    assert isinstance(node, ast.AsyncFunctionDef)


def test_async_for():
    src = "async def f():\n    async for x in aiter:\n        pass\n"
    node = _node_at_position(src, 1, 4)
    assert node is not None
    assert isinstance(node, ast.AsyncFor)


def test_async_with():
    src = "async def f():\n    async with ctx() as c:\n        pass\n"
    node = _node_at_position(src, 1, 4)
    assert node is not None
    assert isinstance(node, ast.AsyncWith)


def test_innermost_node_wins():
    # An await inside an async def — hovering on the await should
    # return the Await, not the enclosing AsyncFunctionDef
    node = _node_at_position(SAMPLE, 3, 4)
    assert isinstance(node, ast.Await)


# ---------------------------------------------------------------------------
# _fake_effect_for
# ---------------------------------------------------------------------------

def test_fake_effect_await():
    node = ast.Await(value=ast.Constant(value=None))
    assert _fake_effect_for(node) == "timing"


def test_fake_effect_async_def():
    node = ast.AsyncFunctionDef(
        name="f", args=ast.arguments(
            posonlyargs=[], args=[], kwonlyargs=[],
            kw_defaults=[], defaults=[],
        ),
        body=[], decorator_list=[], returns=None,
    )
    assert _fake_effect_for(node) == "concurrency"


def test_fake_effect_async_for():
    node = ast.AsyncFor(
        target=ast.Name(id="x"), iter=ast.Name(id="it"),
        body=[], orelse=[],
    )
    assert _fake_effect_for(node) == "io"


def test_fake_effect_async_with():
    node = ast.AsyncWith(items=[], body=[])
    assert _fake_effect_for(node) == "io"


def test_fake_effect_fallback():
    # A node type we don't explicitly handle
    node = ast.Expr(value=ast.Constant(value=None))
    assert _fake_effect_for(node) == "opaque"


# ---------------------------------------------------------------------------
# _format_hover
# ---------------------------------------------------------------------------

def test_format_hover_await():
    node = ast.Await(value=ast.Constant(value=None))
    md = _format_hover("timing", node)
    assert "**Effect:** `timing`" in md
    assert "awaited expression" in md


def test_format_hover_async_def():
    node = ast.AsyncFunctionDef(
        name="greet", args=ast.arguments(
            posonlyargs=[], args=[], kwonlyargs=[],
            kw_defaults=[], defaults=[],
        ),
        body=[], decorator_list=[], returns=None,
    )
    md = _format_hover("concurrency", node)
    assert "**Effect:** `concurrency`" in md
    assert "`greet`" in md


def test_format_hover_async_for():
    node = ast.AsyncFor(
        target=ast.Name(id="x"), iter=ast.Name(id="it"),
        body=[], orelse=[],
    )
    md = _format_hover("io", node)
    assert "**Effect:** `io`" in md
    assert "async for" in md


def test_format_hover_async_with():
    node = ast.AsyncWith(items=[], body=[])
    md = _format_hover("io", node)
    assert "**Effect:** `io`" in md
    assert "async with" in md


def test_format_hover_fallback():
    node = ast.Expr(value=ast.Constant(value=None))
    md = _format_hover("opaque", node)
    assert "**Effect:** `opaque`" in md


def test_syntax_error_propagates():
    # _node_at_position doesn't catch SyntaxError — the hover handler does.
    import pytest
    with pytest.raises(SyntaxError):
        _node_at_position("def (broken syntax", 0, 0)
