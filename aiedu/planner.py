from __future__ import annotations

from typing import Dict, List, Tuple

from .models import LearningPlan, LearningTask
from .utils import make_id, week_start_iso


TASK_LIBRARY: Dict[str, List[Tuple[str, str, str]]] = {
    "math": [
        ("函数与方程训练", "掌握函数建模与方程求解", "medium"),
        ("概率统计专项", "提升概率题和统计题稳定性", "hard"),
        ("错题回炉", "修复高频错误知识点", "easy"),
    ],
    "english": [
        ("阅读理解精练", "提升长文阅读速度与正确率", "medium"),
        ("写作句型升级", "提升论证结构与表达质量", "medium"),
        ("词汇复现计划", "强化高频词汇在语境中的应用", "easy"),
    ],
    "research": [
        ("选题问题定义", "明确研究问题边界和价值", "medium"),
        ("文献矩阵搭建", "建立关键文献脉络", "hard"),
        ("方法设计演练", "形成可执行实验与评估方案", "hard"),
    ],
}


def _subject_weights(tracks: List[str]) -> Dict[str, float]:
    if tracks == ["exam"]:
        return {"math": 0.5, "english": 0.5, "research": 0.0}
    if tracks == ["project"]:
        return {"math": 0.15, "english": 0.2, "research": 0.65}
    return {"math": 0.4, "english": 0.3, "research": 0.3}


def build_learning_plan(learner_id: str, target: str, weekly_hours: float, tracks: List[str]) -> LearningPlan:
    total_minutes = max(120, int(weekly_hours * 60))
    task_count = max(6, min(18, total_minutes // 45))
    weights = _subject_weights(tracks)

    subjects = sorted(weights.keys(), key=lambda key: weights[key], reverse=True)
    tasks: List[LearningTask] = []
    subject_cursor: Dict[str, int] = {"math": 0, "english": 0, "research": 0}

    subject_budgets: Dict[str, int] = {}
    used = 0
    for idx, subject in enumerate(subjects):
        if idx == len(subjects) - 1:
            subject_budgets[subject] = max(0, task_count - used)
        else:
            count = int(round(task_count * weights[subject]))
            subject_budgets[subject] = max(0, count)
            used += subject_budgets[subject]

    total_assigned = sum(subject_budgets.values())
    if total_assigned < task_count:
        subject_budgets[subjects[0]] += task_count - total_assigned
    elif total_assigned > task_count:
        overflow = total_assigned - task_count
        for subject in subjects:
            if overflow <= 0:
                break
            reducible = min(subject_budgets[subject], overflow)
            subject_budgets[subject] -= reducible
            overflow -= reducible

    for subject in subjects:
        for _ in range(subject_budgets[subject]):
            if weights[subject] <= 0:
                continue
            library = TASK_LIBRARY[subject]
            pos = subject_cursor[subject] % len(library)
            title, objective, difficulty = library[pos]
            subject_cursor[subject] += 1
            task = LearningTask(
                task_id=make_id("task"),
                title=title,
                subject=subject,
                objective=objective,
                difficulty=difficulty,
                est_minutes=max(30, total_minutes // task_count),
            )
            tasks.append(task)

    return LearningPlan(
        plan_id=make_id("plan"),
        learner_id=learner_id,
        target=target,
        weekly_hours=weekly_hours,
        week_start=week_start_iso(),
        tracks=tracks,
        tasks=tasks[:task_count],
    )
