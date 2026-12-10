"""SQLite persistence layer for routing logs, feedback, and eval runs."""

from __future__ import annotations

import math
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


class Storage:
    """Thread-safe SQLite repository for routing history, user feedback, and eval metrics."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_db()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self.db_path), timeout=5.0)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def init_db(self) -> None:
        """Create schema tables if they do not exist."""
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS query_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    query TEXT NOT NULL,
                    clip_id TEXT NOT NULL,
                    category TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    reason TEXT NOT NULL,
                    fallback INTEGER NOT NULL,
                    latency_ms REAL NOT NULL,
                    layer TEXT NOT NULL,
                    tokens_used INTEGER NOT NULL DEFAULT 0,
                    cost_usd REAL NOT NULL DEFAULT 0.0,
                    model TEXT NOT NULL,
                    helpful INTEGER DEFAULT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS eval_runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    model_name TEXT NOT NULL,
                    total_cases INTEGER NOT NULL,
                    top1_acc REAL NOT NULL,
                    category_acc REAL NOT NULL,
                    p95_latency_ms REAL NOT NULL,
                    fallback_rate REAL NOT NULL,
                    invalid_clip_rate REAL NOT NULL
                )
                """
            )
            conn.commit()

    def clear_all(self) -> None:
        """Delete all rows from query_logs and eval_runs."""
        with self._connect() as conn:
            conn.execute("DELETE FROM query_logs")
            conn.execute("DELETE FROM eval_runs")
            conn.commit()

    def log_query(self, query: str, result: dict[str, Any]) -> int:
        """Persist a single routed query and return its row ID."""
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO query_logs (
                    created_at, query, clip_id, category, confidence,
                    reason, fallback, latency_ms, layer, tokens_used, cost_usd, model
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    _utc_now(),
                    query,
                    result["clip_id"],
                    result["category"],
                    float(result["confidence"]),
                    result["reason"],
                    1 if result["fallback"] else 0,
                    float(result["latency_ms"]),
                    str(result.get("layer", "keyword")),
                    int(result.get("tokens_used", 0)),
                    float(result.get("cost_usd", 0.0)),
                    str(result.get("model", "unknown")),
                ),
            )
            conn.commit()
            return int(cur.lastrowid)

    def set_feedback(self, log_id: int, helpful: int) -> bool:
        """Attach helpful (1) or unhelpful (-1) feedback to a logged query."""
        if helpful not in (-1, 1):
            raise ValueError("helpful değeri yalnızca 1 veya -1 olabilir.")
        with self._connect() as conn:
            cur = conn.execute("UPDATE query_logs SET helpful = ? WHERE id = ?", (helpful, log_id))
            conn.commit()
            return cur.rowcount > 0

    def list_history(self, *, limit: int = 20, search: str = "", category: str = "") -> list[dict[str, Any]]:
        """Retrieve recent routed queries with optional search and category filtering."""
        clauses: list[str] = []
        params: list[Any] = []
        if search.strip():
            clauses.append("(LOWER(query) LIKE ? OR LOWER(clip_id) LIKE ? OR LOWER(reason) LIKE ?)")
            term = f"%{search.strip().lower()}%"
            params.extend([term, term, term])
        if category.strip() and category != "all":
            clauses.append("category = ?")
            params.append(category.strip())

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = f"""
            SELECT id, created_at, query, clip_id, category, confidence,
                   reason, fallback, latency_ms, layer, tokens_used, cost_usd, model, helpful
            FROM query_logs
            {where_sql}
            ORDER BY id DESC
            LIMIT ?
        """
        params.append(max(1, min(100, int(limit))))

        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [
            {
                "id": r["id"],
                "created_at": r["created_at"],
                "query": r["query"],
                "clip_id": r["clip_id"],
                "category": r["category"],
                "confidence": r["confidence"],
                "reason": r["reason"],
                "fallback": bool(r["fallback"]),
                "latency_ms": r["latency_ms"],
                "layer": r["layer"],
                "tokens_used": r["tokens_used"],
                "cost_usd": r["cost_usd"],
                "model": r["model"],
                "helpful": r["helpful"],
            }
            for r in rows
        ]

    def get_stats(self) -> dict[str, Any]:
        """Compute live operational statistics from query_logs."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT category, fallback, latency_ms, layer, tokens_used, cost_usd, helpful FROM query_logs"
            ).fetchall()

        total = len(rows)
        if total == 0:
            return {
                "total_queries": 0,
                "fallback_count": 0,
                "fallback_rate_pct": 0.0,
                "avg_latency_ms": 0.0,
                "p95_latency_ms": 0.0,
                "avg_cost_usd": 0.0,
                "helpful_positive": 0,
                "helpful_total": 0,
                "by_category": {},
                "by_layer": {},
            }

        latencies = sorted(float(r["latency_ms"]) for r in rows)
        p95_idx = max(0, min(total - 1, math.ceil(0.95 * total) - 1))
        fallback_count = sum(1 for r in rows if r["fallback"])
        helpful_rows = [r["helpful"] for r in rows if r["helpful"] is not None]
        by_cat: dict[str, int] = {}
        by_layer: dict[str, int] = {}
        for r in rows:
            by_cat[r["category"]] = by_cat.get(r["category"], 0) + 1
            by_layer[r["layer"]] = by_layer.get(r["layer"], 0) + 1

        return {
            "total_queries": total,
            "fallback_count": fallback_count,
            "fallback_rate_pct": round((fallback_count / total) * 100, 1),
            "avg_latency_ms": round(sum(latencies) / total, 2),
            "p95_latency_ms": round(latencies[p95_idx], 2),
            "avg_cost_usd": round(sum(float(r["cost_usd"]) for r in rows) / total, 6),
            "helpful_positive": sum(1 for h in helpful_rows if h == 1),
            "helpful_total": len(helpful_rows),
            "by_category": by_cat,
            "by_layer": by_layer,
        }

    def record_eval_run(
        self,
        *,
        model_name: str,
        total_cases: int,
        top1_acc: float,
        category_acc: float,
        p95_latency_ms: float,
        fallback_rate: float,
        invalid_clip_rate: float,
    ) -> int:
        """Persist an evaluation run summary."""
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO eval_runs (
                    created_at, model_name, total_cases, top1_acc,
                    category_acc, p95_latency_ms, fallback_rate, invalid_clip_rate
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    _utc_now(),
                    model_name,
                    total_cases,
                    top1_acc,
                    category_acc,
                    p95_latency_ms,
                    fallback_rate,
                    invalid_clip_rate,
                ),
            )
            conn.commit()
            return int(cur.lastrowid)
