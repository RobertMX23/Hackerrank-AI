from __future__ import annotations

import csv
import sqlite3
from pathlib import Path
from typing import Any


class Repository:
    DB_FILES = {
        "scopes": "case_scopes.sqlite", "ads": "ads.sqlite", "deliveries": "delivery_report.sqlite",
        "outcomes": "outcome_reports.sqlite", "secondary": "secondary_reports.sqlite",
        "ab_tests": "ab_tests.sqlite", "video": "video_segment_metrics.sqlite",
        "ad_limits": "ad_limits.sqlite",
    }
    TABLES = {"scopes":"case_scopes", "ads":"ads", "deliveries":"delivery_report",
              "outcomes":"outcome_reports", "secondary":"secondary_reports", "ab_tests":"ab_tests",
              "video":"video_segment_metrics", "ad_limits":"ad_limits"}

    def __init__(self, root: Path):
        self.root = Path(root)
        self.dataset = self.root / "dataset"
        with (self.dataset / "marketing_requests.csv").open(encoding="utf-8-sig", newline="") as f:
            self.requests = {r["case_id"]: r for r in csv.DictReader(f)}
        self.briefs = self._load_briefs()
        self._columns: dict[str, set[str]] = {}

    def _load_briefs(self) -> dict[str, dict[str, Any]]:
        result = {}
        for path in sorted((self.dataset / "campaign_briefs").glob("*.md")):
            text = path.read_text(encoding="utf-8")
            import re
            match = re.search(r"\*\*Campaign ID\*\*\s*`([^`]+)`", text, re.I)
            if match:
                result[match.group(1)] = {"campaign_id": match.group(1), "filename": path.name, "text": text}
        return result

    def _connect(self, key: str) -> sqlite3.Connection:
        path = (self.dataset / self.DB_FILES[key]).resolve()
        if self.dataset.resolve() not in path.parents:
            raise ValueError("Database path escaped dataset root")
        return sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)

    def _query(self, key: str, sql: str, params: tuple[Any, ...]) -> list[dict[str, Any]]:
        con = self._connect(key)
        con.row_factory = sqlite3.Row
        try:
            return [dict(row) for row in con.execute(sql, params)]
        finally:
            con.close()

    def columns(self, key: str) -> set[str]:
        if key not in self._columns:
            table = self.TABLES[key]
            self._columns[key] = {r["name"] for r in self._query(key, f'PRAGMA table_info("{table}")', ())}
        return self._columns[key]

    def scopes_by_case(self, case_id: str) -> list[dict[str, Any]]:
        return self._query("scopes", "SELECT * FROM case_scopes WHERE case_id=? ORDER BY scope_id", (case_id,))

    def deliveries_by_scope(self, scope_id: str) -> list[dict[str, Any]]:
        return self._query("deliveries", "SELECT * FROM delivery_report WHERE scope_id=? ORDER BY delivery_date, delivery_id", (scope_id,))

    def ads_by_ids(self, ad_ids: list[str]) -> list[dict[str, Any]]:
        return self._query("ads", "SELECT * FROM ads WHERE ad_id IN (" + ",".join("?" for _ in ad_ids) + ") ORDER BY ad_id", tuple(ad_ids)) if ad_ids else []

    def records_by_delivery(self, key: str, delivery_id: str) -> list[dict[str, Any]]:
        table = self.TABLES[key]
        return self._query(key, f'SELECT * FROM "{table}" WHERE delivery_id=? ORDER BY 1', (delivery_id,))

    def experiments_for_deliveries(self, delivery_ids: list[str]) -> list[dict[str, Any]]:
        return self._query("ab_tests", "SELECT * FROM ab_tests WHERE delivery_id IN (" + ",".join("?" for _ in delivery_ids) + ") ORDER BY comparison_id, arm_id, delivery_id", tuple(delivery_ids)) if delivery_ids else []

    def limits_for(self, scope_id: str, ad_id: str) -> list[dict[str, Any]]:
        return self._query("ad_limits", "SELECT * FROM ad_limits WHERE scope_id=? AND ad_id=? ORDER BY reported_on, limit_id", (scope_id, ad_id))
