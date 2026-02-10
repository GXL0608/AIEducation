#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from aiedu.engine import AIEducationEngine


def latest_backlog_id(data_dir: Path) -> str | None:
    path = data_dir / "backlogs.json"
    if not path.exists():
        return None
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not payload:
        return None
    return list(payload.keys())[-1]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run one daily execution cycle for backlog")
    parser.add_argument("--backlog-id", default="")
    parser.add_argument("--data-dir", default="data")
    parser.add_argument("--max-items", type=int, default=5)
    parser.add_argument("--output", default="outputs/daily_cycle_report.md")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    data_dir = ROOT_DIR / args.data_dir
    engine = AIEducationEngine(data_dir=data_dir)

    backlog_id = args.backlog_id.strip() or latest_backlog_id(data_dir)
    if not backlog_id:
        raise SystemExit("No backlog found. Create one with /api/v1/system/backlog/generate first.")

    plan = engine.create_daily_plan(backlog_id=backlog_id, max_items=args.max_items)
    touched = []
    for row in plan.get("items", [])[:2]:
        updated = engine.update_backlog_item_status(
            backlog_id=backlog_id,
            item_id=str(row["item_id"]),
            status="doing",
        )
        touched.append(updated["item_id"])

    lines = [
        "# Daily Execution Report",
        "",
        f"- backlog_id: {backlog_id}",
        f"- daily_plan_id: {plan['plan_id']}",
        f"- selected_items: {len(plan.get('items', []))}",
        f"- moved_to_doing: {len(touched)}",
        "",
        "## Items",
        "",
    ]
    for row in plan.get("items", []):
        lines.append(f"- {row['item_id']} | S{row['sprint']} | {row['owner']} | {row['task']} | {row['status']}")

    out_path = ROOT_DIR / args.output
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"Generated: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
