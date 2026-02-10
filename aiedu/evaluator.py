from __future__ import annotations

from typing import Dict, List


def update_mastery(current: Dict[str, float], score_events: List[Dict[str, float]]) -> Dict[str, float]:
    updated = dict(current)
    for event in score_events:
        subject = str(event.get("subject", "")).lower().strip()
        score = float(event.get("score", 0))
        if subject not in updated:
            updated[subject] = 0.1

        normalized = max(0.0, min(1.0, score / 100.0))
        before = updated[subject]
        updated[subject] = round(before * 0.7 + normalized * 0.3, 4)
    return updated


def build_dashboard(mastery: Dict[str, float], plan_task_count: int, completed_count: int) -> Dict[str, object]:
    completion_rate = 0.0
    if plan_task_count > 0:
        completion_rate = round(completed_count / plan_task_count, 4)

    score_trend = round(sum(mastery.values()) / max(1, len(mastery)) * 100, 2)
    return {
        "mastery": mastery,
        "plan_task_count": plan_task_count,
        "completed_count": completed_count,
        "completion_rate": completion_rate,
        "score_trend_index": score_trend,
    }
