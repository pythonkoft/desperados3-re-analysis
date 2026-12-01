import os
import re
import sqlite3
import time

SRC_ROOT = "/nonexistent/Desperados3/decompiled_cs"
DB_PATH = "/nonexistent/Desperados3/code_index.db"

TYPE_RE = re.compile(
    r"^\s*(?:public|private|protected|internal|sealed|abstract|static|partial|\s)+"
    r"(class|struct|interface|enum)\s+([A-Za-z_][A-Za-z0-9_<>]*)"
)
METHOD_RE = re.compile(
    r"^\s*(?:public|private|protected|internal|static|virtual|override|abstract|sealed|async|extern|new|\s)+"
    r"(?:[A-Za-z_][A-Za-z0-9_<>\[\],\.\?]*\s+)+([A-Za-z_][A-Za-z0-9_]*)\s*\([^;]*\)\s*(?:where\b.*)?$"
)


def find_block_end(lines: list[str], start_idx: int) -> int:
    depth = 0
    seen_brace = False
    n = len(lines)
    for i in range(start_idx, min(start_idx + 1200, n)):
        line = lines[i]
        opens = line.count("{")
        closes = line.count("}")
        if opens > 0:
            seen_brace = True
        depth += opens - closes
        if seen_brace and depth <= 0:
            return i + 1
    return min(start_idx + 40, n)


def main():
    t0 = time.time()
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("PRAGMA journal_mode=WAL")
    cur.execute("PRAGMA synchronous=OFF")
    cur.execute("""
        CREATE TABLE symbols (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            kind TEXT NOT NULL,
            assembly TEXT NOT NULL,
            rel_path TEXT NOT NULL,
            start_line INTEGER NOT NULL,
            end_line INTEGER NOT NULL,
            signature TEXT NOT NULL
        )
    """)
    cur.execute("CREATE INDEX idx_symbols_name ON symbols(name COLLATE NOCASE)")
    cur.execute("CREATE INDEX idx_symbols_kind ON symbols(kind)")
    cur.execute("""
        CREATE VIRTUAL TABLE symbols_fts USING fts5(
            name, signature, assembly, rel_path,
            content='symbols', content_rowid='id'
        )
    """)

    rows = []
    file_count = 0
    for root, _, files in os.walk(SRC_ROOT):
        for fn in files:
            if not fn.endswith(".cs"):
                continue
            full_path = os.path.join(root, fn)
            rel_path = os.path.relpath(full_path, SRC_ROOT)
            assembly = rel_path.split(os.sep, 1)[0]
            file_count += 1
            try:
                with open(full_path, "r", encoding="utf-8", errors="replace") as f:
                    lines = f.read().splitlines()
            except OSError:
                continue

            for idx, line in enumerate(lines):
                m_type = TYPE_RE.match(line)
                if m_type:
                    kind, name = m_type.group(1), m_type.group(2)
                    end_line = find_block_end(lines, idx)
                    rows.append((name, kind, assembly, rel_path, idx + 1, end_line, line.strip()[:220]))
                    continue

                m_meth = METHOD_RE.match(line)
                if m_meth and not line.lstrip().startswith(("if ", "for ", "foreach ", "while ", "switch ", "catch ", "using ", "return ")):
                    name = m_meth.group(1)
                    end_line = find_block_end(lines, idx)
                    rows.append((name, "method", assembly, rel_path, idx + 1, end_line, line.strip()[:220]))

    cur.executemany(
        "INSERT INTO symbols (name, kind, assembly, rel_path, start_line, end_line, signature) VALUES (?, ?, ?, ?, ?, ?, ?)",
        rows,
    )
    cur.execute("INSERT INTO symbols_fts(symbols_fts) VALUES('rebuild')")
    conn.commit()
    conn.close()
    print(f"Indexed {file_count} files, {len(rows)} symbols in {time.time() - t0:.2f}s -> {DB_PATH}")


if __name__ == "__main__":
    main()
