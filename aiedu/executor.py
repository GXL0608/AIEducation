from __future__ import annotations

import datetime as dt
from typing import Any, Dict, List

from .utils import make_id, now_iso


def _priority_rank(value: str) -> int:
    normalized = value.strip().upper()
    if normalized == "P0":
        return 0
    if normalized == "P1":
        return 1
    if normalized == "P2":
        return 2
    return 3


def _normalize_date(day: str | None) -> str:
    if not day:
        return dt.date.today().isoformat()
    return day


def build_daily_execution_plan(
    backlog: Dict[str, Any],
    day: str | None = None,
    max_items: int = 5,
) -> Dict[str, Any]:
    all_items = list(backlog.get("items", []))
    todo_items = [item for item in all_items if str(item.get("status", "todo")) != "done"]
    todo_items.sort(key=lambda x: (int(x.get("sprint", 999)), _priority_rank(str(x.get("priority", "P3")))))

    selected = todo_items[: max(1, max_items)]
    milestones: List[Dict[str, Any]] = []

    by_sprint: Dict[int, int] = {}
    for row in selected:
        sprint = int(row.get("sprint", 0))
        by_sprint[sprint] = by_sprint.get(sprint, 0) + 1

    for sprint, count in sorted(by_sprint.items()):
        milestones.append(
            {
                "milestone_id": make_id("ms"),
                "title": f"Sprint {sprint} daily checkpoint",
                "expected_items": count,
            }
        )

    return {
        "plan_id": make_id("dayplan"),
        "backlog_id": backlog.get("backlog_id"),
        "project_name": backlog.get("project_name"),
        "day": _normalize_date(day),
        "created_at": now_iso(),
        "items": selected,
        "milestones": milestones,
    }


def compute_backlog_progress(backlog: Dict[str, Any]) -> Dict[str, Any]:
    items = list(backlog.get("items", []))
    total = len(items)
    done = len([row for row in items if str(row.get("status")) == "done"])
    doing = len([row for row in items if str(row.get("status")) == "doing"])
    todo = total - done - doing

    completion_rate = 0.0
    if total > 0:
        completion_rate = round(done / total, 4)

    return {
        "total_items": total,
        "done_items": done,
        "doing_items": doing,
        "todo_items": todo,
        "completion_rate": completion_rate,
    }
