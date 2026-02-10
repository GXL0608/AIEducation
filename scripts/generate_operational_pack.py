#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from aiedu.engine import AIEducationEngine


def to_markdown_run(run: dict) -> str:
    lines = [
        "# Team Build Run Report",
        "",
        f"- run_id: {run['run_id']}",
        f"- project_name: {run['project_name']}",
        f"- final_status: {run['final_status']}",
        "",
        "## Rounds",
        "",
    ]
    for row in run.get("rounds", []):
        lines.append(f"- Round {row['round']}: {row['decision']} | findings={len(row['findings'])}")
    lines.append("")
    lines.append("## Findings")
    lines.append("")
    for row in run.get("rounds", []):
        for item in row.get("findings", []):
            lines.append(f"- {item}")
    if lines[-1] == "":
        return "\n".join(lines)
    return "\n".join(lines) + "\n"


def to_markdown_backlog(backlog: dict) -> str:
    lines = [
        "# Sprint Backlog",
        "",
        f"- backlog_id: {backlog['backlog_id']}",
        f"- project_name: {backlog['project_name']}",
        f"- sprint_count: {backlog['sprint_count']}",
        "",
        "## Items",
        "",
    ]
    for item in backlog.get("items", []):
        lines.append(
            f"- S{item['sprint']} | {item['priority']} | {item['owner']} | {item['task']} ({item['status']})"
        )
    return "\n".join(lines) + "\n"


def export_backlog_csv(path: Path, backlog: dict) -> None:
    fields = ["item_id", "sprint", "phase_id", "owner", "role_id", "task", "priority", "status"]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in backlog.get("items", []):
            writer.writerow({key: row.get(key, "") for key in fields})


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate operational run + backlog pack")
    parser.add_argument("--project", default="AI 原生教育系统")
    parser.add_argument("--objective", default="通过审查并交付 MVP")
    parser.add_argument("--sprints", type=int, default=2)
    parser.add_argument("--output", default="outputs/operational_pack")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)

    engine = AIEducationEngine(data_dir=ROOT_DIR / "data")
    run = engine.create_team_build_run(
        project_name=args.project,
        objective=args.objective,
        checks={
            "tests_passed": True,
            "p0_closed": True,
            "rollback_ready": True,
            "observability_ready": True,
        },
        max_rounds=2,
    )
    backlog = engine.create_sprint_backlog(project_name=args.project, sprint_count=args.sprints)
    first_item = backlog["items"][0] if backlog.get("items") else None
    if first_item is not None:
        engine.update_backlog_item_status(
            backlog_id=str(backlog["backlog_id"]),
            item_id=str(first_item["item_id"]),
            status="doing",
        )
    daily_plan = engine.create_daily_plan(backlog_id=str(backlog["backlog_id"]), max_items=6)

    (out_dir / "run.json").write_text(json.dumps(run, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "backlog.json").write_text(json.dumps(backlog, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "daily_plan.json").write_text(json.dumps(daily_plan, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "run.md").write_text(to_markdown_run(run), encoding="utf-8")
    (out_dir / "backlog.md").write_text(to_markdown_backlog(backlog), encoding="utf-8")
    export_backlog_csv(out_dir / "backlog.csv", backlog)

    print(f"Generated: {out_dir / 'run.json'}")
    print(f"Generated: {out_dir / 'backlog.json'}")
    print(f"Generated: {out_dir / 'daily_plan.json'}")
    print(f"Generated: {out_dir / 'run.md'}")
    print(f"Generated: {out_dir / 'backlog.md'}")
    print(f"Generated: {out_dir / 'backlog.csv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
