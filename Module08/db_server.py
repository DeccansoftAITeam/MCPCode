"""Database Tool Server - narrow, read-only tools over a SQLite database."""
import os
import sqlite3
import sys
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

DB_PATH = Path(os.environ.get("DB_PATH", "./store.db")).resolve()
MAX_ROWS = int(os.environ.get("MAX_ROWS", "100"))
ALLOWED_PREFIXES = ("SELECT", "WITH")
READ_ONLY = ToolAnnotations(read_only_hint=True, destructive_hint=False, open_world_hint=False)

mcp = MCPServer("Database Tool Server")

class Column(BaseModel):
    name: str
    type: str
    notnull: bool
    pk: bool

class QueryResult(BaseModel):
    columns: list[str]
    row_count: int
    max_rows: int
    rows: list[dict[str, Any]]

def _connect() -> sqlite3.Connection:
    """Guard 1: open a READ-ONLY connection. Any write attempt fails at the driver level."""
    if not DB_PATH.exists():
        raise ToolError(f"Database not found at {DB_PATH}. Run: python seed_db.py")
    conn = sqlite3.connect(f"file:{DB_PATH.as_posix()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _ensure_safe(sql: str) -> str:
    """Guards 2 and 3: allow only a single read-only SELECT/WITH statement."""
    stripped = sql.strip().rstrip(";").strip()
    if ";" in stripped:
        raise ToolError("Only a single statement is allowed (no ';').")
    if not stripped.upper().startswith(ALLOWED_PREFIXES):
        raise ToolError("Only read-only SELECT/WITH queries are allowed.")
    return stripped


@mcp.tool(annotations=READ_ONLY)
def list_tables() -> list[str]:
    """List the user tables in the database. Call this first to explore the schema."""
    conn = _connect()
    try:
        rows = conn.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall()
    finally:
        conn.close()
    return [r["name"] for r in rows]


@mcp.tool(annotations=READ_ONLY)
def describe_table(table: str) -> list[Column]:
    """Return the column definitions (name, type, not-null, primary-key) for a table."""
    conn = _connect()
    try:
        # Guard 6: the identifier must be a real table (PRAGMA cannot be parameterized).
        valid = {r["name"] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if table not in valid:
            raise ToolError(f"Unknown table: '{table}'. Call list_tables to see valid names.")
        cols = conn.execute(f'PRAGMA table_info("{table}")').fetchall()
    finally:
        conn.close()
    return [Column(name=c["name"], type=c["type"], notnull=bool(c["notnull"]), pk=bool(c["pk"])) for c in cols]


@mcp.tool(annotations=READ_ONLY)
def query(sql: str, params: list[str] | None = None) -> QueryResult:
    """Run a read-only SELECT/WITH query.

    Use ? placeholders in `sql` and pass values in `params` to stay injection-safe,
    e.g. sql="SELECT * FROM products WHERE category = ?", params=["hardware"].
    At most MAX_ROWS rows are returned.
    """
    safe_sql = _ensure_safe(sql)
    conn = _connect()
    try:
        cur = conn.execute(safe_sql, params or [])            # Guard 4: bound parameters
        cols = [d[0] for d in cur.description] if cur.description else []
        rows = [dict(r) for r in cur.fetchmany(MAX_ROWS)]     # Guard 5: row limit
    except sqlite3.Error as exc:
        raise ToolError(f"Query failed: {exc}")
    finally:
        conn.close()
    return QueryResult(columns=cols, row_count=len(rows), max_rows=MAX_ROWS, rows=rows)

if __name__ == "__main__":
    print(f"Database Tool Server (read-only) using {DB_PATH}", file=sys.stderr)
    mcp.run()
