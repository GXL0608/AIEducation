from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Dict, List


@dataclass
class LearningTask:
    task_id: str
    title: str
    subject: str
    objective: str
    difficulty: str
    est_minutes: int
    status: str = "todo"

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


@dataclass
class LearningPlan:
    plan_id: str
    learner_id: str
    target: str
    weekly_hours: float
    week_start: str
    tracks: List[str]
    tasks: List[LearningTask] = field(default_factory=list)

    def to_dict(self) -> Dict[str, object]:
        data = asdict(self)
        data["tasks"] = [task.to_dict() for task in self.tasks]
        return data


@dataclass
class LearnerProfile:
    learner_id: str
    name: str
    target: str
    weekly_hours: float
    exam_track: bool
    project_track: bool
    created_at: str
    mastery: Dict[str, float] = field(default_factory=lambda: {"math": 0.2, "english": 0.2, "research": 0.1})

    def tracks(self) -> List[str]:
        result: List[str] = []
        if self.exam_track:
            result.append("exam")
        if self.project_track:
            result.append("project")
        return result

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


@dataclass
class TutorReply:
    learner_id: str
    subject: str
    reply: str
    next_action: str

    def to_dict(self) -> Dict[str, str]:
        return asdict(self)


@dataclass
class MentorReply:
    learner_id: str
    topic: str
    stage: str
    guidance: str
    deliverable: str

    def to_dict(self) -> Dict[str, str]:
        return asdict(self)


@dataclass
class ReviewDecision:
    release_id: str
    status: str
    findings: List[str]
    decision_reason: str

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)
