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
    engine = AIEducationEngine(data_dir=Path("data"))
    learner = engine.create_learner(
        name="Demo User",
        target="高考英语提分 + AI 教育科研训练",
        weekly_hours=10,
    )
    learner_id = str(learner["learner_id"])

    plan = engine.generate_learning_plan(learner_id)
    tutor = engine.tutor_session(learner_id, "english", "阅读题总是定位不到证据句怎么办？")
    mentor = engine.mentor_session(learner_id, "AI 导师系统效果评估", "method")
    eval_result = engine.submit_evaluation(
        learner_id,
        [
            {"subject": "english", "score": 81},
            {"subject": "math", "score": 73},
            {"subject": "research", "score": 68},
        ],
    )
    dashboard = engine.learner_dashboard(learner_id)

    payload = {
        "learner": learner,
        "plan_summary": {"plan_id": plan["plan_id"], "task_count": len(plan["tasks"])},
        "tutor": tutor,
        "mentor": mentor,
        "evaluation": eval_result,
        "dashboard": dashboard,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
