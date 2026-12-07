"""Filesystem Resource Server - read-only access to documents under a sandboxed root.

Security model:
  * Sandbox: only files under ROOT are ever exposed.
  * Path containment: every request is resolved and checked to stay inside ROOT.
  * Read-only: no write/delete/move operations are exposed.
"""
import os
import sys
from pathlib import Path

from pydantic import BaseModel

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ResourceError, ResourceNotFoundError, ToolError
from mcp.types import ToolAnnotations

# Sandbox root: only files under here are exposed. Override with DOCS_ROOT.
ROOT = Path(os.environ.get("DOCS_ROOT", "./documents")).resolve()

mcp = MCPServer("Filesystem Resource Server", instructions=f"Read-only documents under {ROOT}.")

class DocumentList(BaseModel):
    root: str
    total: int
    documents: list[str]

READ_ONLY = ToolAnnotations(read_only_hint=True, destructive_hint=False, open_world_hint=False)

def _safe_path(relative: str, error: type[Exception] = ToolError) -> Path:
    """Return the absolute path for `relative`, but only if it stays inside ROOT."""
    absolute_path = (ROOT / relative).resolve()   # resolve() collapses .. and follows symlinks
    if not absolute_path.is_relative_to(ROOT):
        raise error(f"Access denied: '{relative}' is outside the sandbox")
    return absolute_path


@mcp.tool(annotations=READ_ONLY)
def list_documents(subdir: str = "") -> DocumentList:
    """List readable documents under the sandbox root (recursively), as paths relative to the root."""
    base = _safe_path(subdir)
    if not base.is_dir():
        raise ToolError(f"Not a directory: '{subdir}'. Call list_documents with no arguments to see the tree.")
    files = sorted(p.relative_to(ROOT).as_posix() for p in base.rglob("*") if p.is_file())
    return DocumentList(root=str(ROOT), total=len(files), documents=files)


@mcp.tool(annotations=READ_ONLY)
def read_file(filepath: str) -> str:
    """Read any document (including nested ones) by its path relative to the sandbox root, e.g. notes/todo.txt."""
    target = _safe_path(filepath)
    if not target.is_file():
        raise ToolError(f"Not a file: '{filepath}'. Use list_documents to find valid paths.")
    return target.read_text(encoding="utf-8", errors="replace")


@mcp.resource("docs://{filename}", mime_type="text/plain")
def read_document(filename: str) -> str:
    """Read a top-level document as an addressable resource (read-only context)."""
    target = _safe_path(filename, ResourceError)
    if not target.is_file():
        raise ResourceNotFoundError(f"No document named '{filename}'")
    return target.read_text(encoding="utf-8", errors="replace")


if __name__ == "__main__":
    print(f"Serving read-only documents from {ROOT}", file=sys.stderr)   # stderr, never stdout
    mcp.run()
