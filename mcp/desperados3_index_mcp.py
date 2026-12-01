import os
import re
import sqlite3
from typing import Optional
from mcp.server.mcpserver import MCPServer

SRC_ROOT = "/nonexistent/Desperados3/decompiled_cs"
DB_PATH = "/nonexistent/Desperados3/code_index.db"
CONTEXT_PATH = "/nonexistent/Desperados3/CONTEXT.md"

mcp = MCPServer("desperados3-index")


@mcp.tool()
def get_context() -> str:
    """Return the compact Desperados III project context and token-saving rules."""
    if not os.path.exists(CONTEXT_PATH):
        return "CONTEXT.md not found."
    with open(CONTEXT_PATH, "r", encoding="utf-8") as f:
        return f.read()


@mcp.tool()
def find_symbol(
    query: str,
    kind: Optional[str] = None,
    assembly: Optional[str] = None,
    limit: int = 20,
) -> str:
    """Find C# classes, structs, interfaces, enums, or methods in Desperados III by name or FTS query."""
    limit = max(1, min(limit, 50))
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    cur = conn.cursor()

    where = ["(name LIKE ? OR id IN (SELECT rowid FROM symbols_fts WHERE symbols_fts MATCH ?))"]
    fts_q = '"' + query.replace('"', '""') + '"*'
    params: list = [f"%{query}%", fts_q]

    if kind:
        where.append("kind = ?")
        params.append(kind)
    if assembly:
        where.append("assembly = ?")
        params.append(assembly)

    sql = f"""
        SELECT kind, name, rel_path, start_line, end_line, signature
        FROM symbols
        WHERE {' AND '.join(where)}
        ORDER BY (CASE WHEN lower(name) = lower(?) THEN 0 WHEN lower(name) LIKE lower(?) THEN 1 ELSE 2 END),
                 (end_line - start_line) ASC
        LIMIT ?
    """
    params.extend([query, f"{query}%", limit])
    try:
        rows = cur.execute(sql, params).fetchall()
    except sqlite3.OperationalError:
        rows = cur.execute(
            "SELECT kind, name, rel_path, start_line, end_line, signature FROM symbols WHERE name LIKE ? LIMIT ?",
            (f"%{query}%", limit),
        ).fetchall()
    conn.close()

    if not rows:
        return f"No symbols matched '{query}'."
    out = [f"{k} {n} -> {p}#L{s}-L{e} | {sig}" for k, n, p, s, e, sig in rows]
    return "\n".join(out)


@mcp.tool()
def read_symbol(rel_path: str, start_line: int, end_line: int, max_lines: int = 150) -> str:
    """Read a specific line range from a decompiled C# file in decompiled_cs/."""
    safe_root = os.path.realpath(SRC_ROOT)
    target = os.path.realpath(os.path.join(safe_root, rel_path))
    if not target.startswith(safe_root + os.sep) or not os.path.isfile(target):
        return f"Invalid file path: {rel_path}"

    max_lines = max(1, min(max_lines, 300))
    start_line = max(1, start_line)
    end_line = min(end_line, start_line + max_lines - 1)

    with open(target, "r", encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()

    total = len(lines)
    start_idx = start_line - 1
    end_idx = min(end_line, total)
    snippet = [f"{i + 1}: {lines[i]}" for i in range(start_idx, end_idx)]
    header = f"[{rel_path} L{start_line}-L{end_idx} of {total}]"
    return header + "\n" + "\n".join(snippet)


@mcp.tool()
def search_code(pattern: str, assembly: Optional[str] = None, limit: int = 20) -> str:
    """Search decompiled C# files for a regex or text pattern and return compact line matches."""
    limit = max(1, min(limit, 50))
    search_root = os.path.join(SRC_ROOT, assembly) if assembly else SRC_ROOT
    if not os.path.isdir(search_root):
        return f"Invalid assembly directory: {assembly}"

    try:
        rx = re.compile(pattern, re.IGNORECASE)
    except re.error as e:
        return f"Invalid regex: {e}"

    matches = []
    for root, _, files in os.walk(search_root):
        for fn in files:
            if not fn.endswith(".cs"):
                continue
            fp = os.path.join(root, fn)
            rel = os.path.relpath(fp, SRC_ROOT)
            try:
                with open(fp, "r", encoding="utf-8", errors="replace") as f:
                    for idx, line in enumerate(f, 1):
                        if rx.search(line):
                            matches.append(f"{rel}:{idx}: {line.strip()[:160]}")
                            if len(matches) >= limit:
                                return "\n".join(matches)
            except OSError:
                continue

    return "\n".join(matches) if matches else f"No matches for '{pattern}'."


if __name__ == "__main__":
    mcp.run(transport="stdio")
