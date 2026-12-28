"""Execute and verify all 25 SQL analytical queries against reel_insights.db."""

from __future__ import annotations

import re
import sqlite3
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import config


def parse_named_queries(sql_path: Path) -> list[tuple[str, str]]:
    """Split a SQL file by `-- QUERY NN: <Title>` comment headers."""
    text = sql_path.read_text(encoding="utf-8")
    pattern = re.compile(r"^--\s*(QUERY\s+\d+:\s*.+)$", re.MULTILINE)
    matches = list(pattern.finditer(text))
    queries: list[tuple[str, str]] = []
    for idx, match in enumerate(matches):
        title = match.group(1).strip()
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        sql_body = text[start:end].strip().rstrip(";")
        if sql_body:
            queries.append((title, sql_body))
    return queries


def main() -> None:
    print("=== Reel Insights: Running & Verifying SQL Analytical Queries ===")
    if not config.DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found at {config.DB_PATH}. Run scripts/02_build_database.py first."
        )

    queries = parse_named_queries(config.ANALYSIS_SQL_FILE)
    if not queries:
        raise ValueError("No named queries found in sql/02_analysis_queries.sql")

    summary_lines = [
        "# Reel Insights — SQL Query Execution Summary",
        "",
        f"Database: `{config.DB_PATH.name}` | Total queries executed: **{len(queries)}**",
        "",
    ]

    with sqlite3.connect(config.DB_PATH) as conn:
        for title, sql_body in queries:
            df = pd.read_sql_query(sql_body, conn)
            print(f"  [OK] {title} ({len(df)} row(s))")
            summary_lines.append(f"## {title}")
            summary_lines.append("")
            if df.empty:
                summary_lines.append("_No rows returned._")
            else:
                # Render clean markdown table (limit preview to 10 rows)
                preview = df.head(10).astype(object).fillna("NULL")
                cols = list(preview.columns)
                summary_lines.append("| " + " | ".join(cols) + " |")
                summary_lines.append("| " + " | ".join(["---"] * len(cols)) + " |")
                for row in preview.itertuples(index=False, name=None):
                    vals = [str(v).replace("|", "\\|") for v in row]
                    summary_lines.append("| " + " | ".join(vals) + " |")
                if len(df) > 10:
                    summary_lines.append(f"\n_Showing top 10 of {len(df)} rows._")
            summary_lines.append("")

    config.QUERY_SUMMARY_FILE.write_text("\n".join(summary_lines), encoding="utf-8")
    print(f"\nAll {len(queries)} SQL queries succeeded!")
    print(f"Saved summary report: {config.QUERY_SUMMARY_FILE}")


if __name__ == "__main__":
    main()
