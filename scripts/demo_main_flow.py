#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from aiedu.engine import AIEducationEngine


def main() -> int:
    engine = AIEducationEngine(data_dir=ROOT_DIR / "data")
    start = engine.start_main_product_flow(
        name="MainFlow Demo",
        target="应试 + 能力双轨提升",
        weekly_hours=10,
        project_name="主流程演示项目",
        sprint_count=2,
        max_daily_items=5,
    )
    learner_id = str(start["learner"]["learner_id"])

    steps = []
    while True:
        adv = engine.advance_main_product_flow(learner_id)
        steps.append({"stage": adv["executed_stage"], "progress": adv["flow"]["progress"]})
        if adv["executed_stage"] is None:
            break

    payload = {
        "learner_id": learner_id,
        "flow_id": start["flow"]["flow_id"],
        "initial_progress": start["flow"]["progress"],
        "steps": steps,
        "final_flow": engine.get_main_product_flow(learner_id),
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
