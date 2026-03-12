"""AsyncEffects standalone LSP server — day-one fake-effect PoC.

Handles textDocument/hover and returns a hardcoded effect annotation
to prove the LSP plumbing works end-to-end.

Run with: async-effects (stdio) or async-effects --tcp --port 2087
"""

import ast
import logging

from lsprotocol import types
from pygls.lsp.server import LanguageServer

log = logging.getLogger(__name__)

server = LanguageServer("async-effects", "v0.1.0")

ASYNC_NODE_TYPES = (
    ast.Await,
    ast.AsyncFunctionDef,
    ast.AsyncFor,
    ast.AsyncWith,
)


def _node_at_position(
    source: str, line: int, col: int
) -> ast.AST | None:
    """Find the innermost AST node covering (line, col).

    Returns None if the position doesn't land on an interesting node.
    line and col are 0-based (LSP convention).
    """
    tree = ast.parse(source)
    # ast uses 1-based lines
    target_line = line + 1
    target_col = col

    best: ast.AST | None = None
    for node in ast.walk(tree):
        if not isinstance(node, ASYNC_NODE_TYPES):
            continue
        # Check the cursor falls within the node's full span
        if node.end_lineno is None or node.end_col_offset is None:
            continue
        if node.lineno > target_line or node.end_lineno < target_line:
            continue
        if node.lineno == target_line and node.col_offset > target_col:
            continue
        if node.end_lineno == target_line and node.end_col_offset <= target_col:
            continue
        # Prefer the narrowest (innermost) match by span size
        if best is None or _span_size(node, source) < _span_size(best, source):
            best = node
    return best


def _span_size(node: ast.AST, source: str) -> int:
    """Approximate character span of a node for tiebreaking."""
    lines = source.splitlines(keepends=True)
    start = sum(len(lines[i]) for i in range(node.lineno - 1)) + node.col_offset
    end = sum(len(lines[i]) for i in range(node.end_lineno - 1)) + node.end_col_offset
    return end - start


def _fake_effect_for(node: ast.AST) -> str:
    """Return a placeholder effect label for any async-relevant node.

    Day-one PoC: returns a hardcoded label so we can verify the hover
    response renders in the editor. Real inference comes later.
    """
    if isinstance(node, ast.Await):
        return "timing"
    if isinstance(node, ast.AsyncFunctionDef):
        return "concurrency"
    if isinstance(node, ast.AsyncFor):
        return "io"
    if isinstance(node, ast.AsyncWith):
        return "io"
    return "opaque"


def _format_hover(effect: str, node: ast.AST) -> str:
    """Build the Markdown string shown in the hover popup."""
    if isinstance(node, ast.Await):
        return f"**Effect:** `{effect}`\n\n_awaited expression_"
    if isinstance(node, ast.AsyncFunctionDef):
        return (
            f"**Effect:** `{effect}`\n\n"
            f"_async def_ `{node.name}`"
        )
    if isinstance(node, ast.AsyncFor):
        return f"**Effect:** `{effect}`\n\n_async for_"
    if isinstance(node, ast.AsyncWith):
        return f"**Effect:** `{effect}`\n\n_async with_"
    return f"**Effect:** `{effect}`"


@server.feature(types.TEXT_DOCUMENT_HOVER)
def hover(params: types.HoverParams) -> types.Hover | None:
    """Return an effect annotation when hovering over async constructs."""
    document = server.workspace.get_text_document(params.text_document.uri)
    source = document.source
    line = params.position.line
    col = params.position.character

    try:
        node = _node_at_position(source, line, col)
    except SyntaxError:
        return None

    if node is None:
        return None

    effect = _fake_effect_for(node)
    return types.Hover(
        contents=types.MarkupContent(
            kind=types.MarkupKind.Markdown,
            value=_format_hover(effect, node),
        )
    )


def main():
    import argparse

    parser = argparse.ArgumentParser(description="AsyncEffects LSP server")
    parser.add_argument("--tcp", action="store_true", help="Use TCP instead of stdio")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=2087)
    args = parser.parse_args()

    if args.tcp:
        server.start_tcp(args.host, args.port)
    else:
        server.start_io()


if __name__ == "__main__":
    main()
