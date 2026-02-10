from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any, Dict, List

from .evaluator import build_dashboard, update_mastery
from .executor import build_daily_execution_plan, compute_backlog_progress
from .flow import init_flow_state, mark_stage_done, next_todo_stage
from .mentor import build_mentor_reply
from .models import LearnerProfile
from .planner import build_learning_plan
from .reviewer import gate_check
from .storage import JSONStorage
from .teamwork import execute_team_build, generate_backlog
from .tutor import build_tutor_reply
from .utils import make_id, now_iso


class AIEducationEngine:
    def __init__(self, data_dir: Path, config_dir: Path | None = None) -> None:
        self.storage = JSONStorage(data_dir)
        if config_dir is None:
            config_dir = Path(__file__).resolve().parent.parent / "config"
        self.config_dir = config_dir

    def _mark_flow_stage_if_exists(self, learner_id: str, stage_id: str) -> None:
        state = self.storage.get_flow_state(learner_id)
        if state is None:
            return
        updated = mark_stage_done(state, stage_id)
        self.storage.save_flow_state(learner_id, updated)

    def _hash_password(self, raw: str) -> str:
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def _require_user(self, user_id: str) -> Dict[str, Any]:
        user = self.storage.get_user(user_id)
        if user is None:
            raise ValueError(f"user not found: {user_id}")
        return user

    def _public_user(self, user: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "user_id": user["user_id"],
            "name": user["name"],
            "email": user["email"],
            "role": user.get("role", "learner"),
            "plan": user.get("plan", "FREE"),
            "learner_id": user.get("learner_id"),
            "created_at": user.get("created_at"),
            "updated_at": user.get("updated_at"),
        }

    def create_learner(
        self,
        name: str,
        target: str,
        weekly_hours: float,
        exam_track: bool = True,
        project_track: bool = True,
    ) -> Dict[str, object]:
        learner = LearnerProfile(
            learner_id=make_id("learner"),
            name=name.strip(),
            target=target.strip(),
            weekly_hours=weekly_hours,
            exam_track=exam_track,
            project_track=project_track,
            created_at=now_iso(),
        )
        payload = learner.to_dict()
        self.storage.save_learner(payload)
        self.storage.append_event(
            {"event": "learner_created", "learner_id": payload["learner_id"], "created_at": now_iso()}
        )
        return payload

    def _require_learner(self, learner_id: str) -> Dict[str, object]:
        learner = self.storage.get_learner(learner_id)
        if not learner:
            raise ValueError(f"learner not found: {learner_id}")
        return learner

    def generate_learning_plan(
        self,
        learner_id: str,
        target: str | None = None,
        weekly_hours: float | None = None,
    ) -> Dict[str, object]:
        learner = self._require_learner(learner_id)
        plan = build_learning_plan(
            learner_id=learner_id,
            target=(target or str(learner["target"])),
            weekly_hours=float(weekly_hours or learner["weekly_hours"]),
            tracks=[
                track
                for track in ("exam", "project")
                if bool(learner.get(f"{track}_track", True))
            ],
        )
        payload = plan.to_dict()
        self.storage.save_plan(learner_id, payload)
        self.storage.append_event(
            {
                "event": "learning_plan_generated",
                "learner_id": learner_id,
                "plan_id": payload["plan_id"],
                "created_at": now_iso(),
            }
        )
        return payload

    def tutor_session(self, learner_id: str, subject: str, message: str) -> Dict[str, str]:
        self._require_learner(learner_id)
        reply = build_tutor_reply(learner_id, subject, message)
        payload = reply.to_dict()
        payload["created_at"] = now_iso()
        self.storage.append_session(learner_id, payload)
        self.storage.append_event(
            {
                "event": "tutor_session",
                "learner_id": learner_id,
                "subject": subject,
                "created_at": now_iso(),
            }
        )
        self._mark_flow_stage_if_exists(learner_id, "tutor")
        return payload

    def mentor_session(self, learner_id: str, topic: str, stage: str) -> Dict[str, str]:
        self._require_learner(learner_id)
        reply = build_mentor_reply(learner_id, topic, stage)
        payload = reply.to_dict()
        payload["created_at"] = now_iso()
        self.storage.append_mentor(learner_id, payload)
        self.storage.append_event(
            {
                "event": "mentor_session",
                "learner_id": learner_id,
                "stage": stage,
                "created_at": now_iso(),
            }
        )
        self._mark_flow_stage_if_exists(learner_id, "mentor")
        return payload

    def submit_evaluation(self, learner_id: str, score_events: List[Dict[str, float]]) -> Dict[str, object]:
        learner = self._require_learner(learner_id)
        mastery = update_mastery(dict(learner.get("mastery", {})), score_events)
        learner["mastery"] = mastery
        learner["updated_at"] = now_iso()
        self.storage.save_learner(learner)
        row = {"learner_id": learner_id, "events": score_events, "created_at": now_iso()}
        self.storage.append_evaluation(learner_id, row)
        self.storage.append_event(
            {"event": "evaluation_submitted", "learner_id": learner_id, "created_at": now_iso()}
        )
        self._mark_flow_stage_if_exists(learner_id, "evaluation")
        return {"learner_id": learner_id, "mastery": mastery}

    def learner_dashboard(self, learner_id: str) -> Dict[str, object]:
        learner = self._require_learner(learner_id)
        plan = self.storage.latest_plan(learner_id) or {"tasks": []}
        evaluations = self.storage.list_evaluations(learner_id)
        completed_count = len(evaluations)
        payload = {
            "learner_id": learner_id,
            "name": learner.get("name"),
            "target": learner.get("target"),
            "dashboard": build_dashboard(
                mastery=dict(learner.get("mastery", {})),
                plan_task_count=len(plan.get("tasks", [])),
                completed_count=completed_count,
            ),
            "latest_plan_id": plan.get("plan_id"),
        }
        self._mark_flow_stage_if_exists(learner_id, "dashboard")
        return payload

    def review_gate_check(self, release_id: str, checks: List[Dict[str, object]]) -> Dict[str, object]:
        decision = gate_check(release_id, checks).to_dict()
        self.storage.save_review(release_id, decision)
        return decision

    def create_team_build_run(
        self,
        project_name: str,
        objective: str,
        checks: Dict[str, bool] | None = None,
        max_rounds: int = 2,
    ) -> Dict[str, object]:
        payload = execute_team_build(
            project_name=project_name,
            objective=objective,
            agents_path=self.config_dir / "agents.json",
            workflow_path=self.config_dir / "workflow.json",
            checks=checks,
            max_rounds=max_rounds,
        )
        self.storage.save_build_run(str(payload["run_id"]), payload)
        self.storage.append_event(
            {"event": "team_build_run", "run_id": payload["run_id"], "created_at": now_iso()}
        )
        return payload

    def get_team_build_run(self, run_id: str) -> Dict[str, object]:
        payload = self.storage.get_build_run(run_id)
        if payload is None:
            raise ValueError(f"build run not found: {run_id}")
        return payload

    def create_sprint_backlog(self, project_name: str, sprint_count: int = 2) -> Dict[str, object]:
        payload = generate_backlog(
            project_name=project_name,
            agents_path=self.config_dir / "agents.json",
            workflow_path=self.config_dir / "workflow.json",
            sprint_count=sprint_count,
        )
        self.storage.save_backlog(str(payload["backlog_id"]), payload)
        self.storage.append_event(
            {"event": "backlog_created", "backlog_id": payload["backlog_id"], "created_at": now_iso()}
        )
        return payload

    def get_sprint_backlog(self, backlog_id: str) -> Dict[str, object]:
        payload = self.storage.get_backlog(backlog_id)
        if payload is None:
            raise ValueError(f"backlog not found: {backlog_id}")
        return payload

    def update_backlog_item_status(self, backlog_id: str, item_id: str, status: str) -> Dict[str, object]:
        normalized = status.strip().lower()
        if normalized not in {"todo", "doing", "done", "blocked"}:
            raise ValueError("invalid status, expected one of: todo, doing, done, blocked")
        backlog = self.storage.update_backlog_item_status(backlog_id, item_id, normalized)
        self.storage.append_event(
            {
                "event": "backlog_item_updated",
                "backlog_id": backlog_id,
                "item_id": item_id,
                "status": normalized,
                "created_at": now_iso(),
            }
        )
        return {
            "backlog_id": backlog_id,
            "item_id": item_id,
            "status": normalized,
            "progress": compute_backlog_progress(backlog),
        }

    def create_daily_plan(self, backlog_id: str, day: str | None = None, max_items: int = 5) -> Dict[str, object]:
        backlog = self.get_sprint_backlog(backlog_id)
        payload = build_daily_execution_plan(backlog, day=day, max_items=max_items)
        self.storage.save_daily_plan(str(payload["plan_id"]), payload)
        self.storage.append_event(
            {
                "event": "daily_plan_created",
                "backlog_id": backlog_id,
                "plan_id": payload["plan_id"],
                "created_at": now_iso(),
            }
        )
        return payload

    def get_daily_plan(self, plan_id: str) -> Dict[str, object]:
        payload = self.storage.get_daily_plan(plan_id)
        if payload is None:
            raise ValueError(f"daily plan not found: {plan_id}")
        return payload

    def start_main_product_flow(
        self,
        *,
        name: str,
        target: str,
        weekly_hours: float,
        project_name: str,
        sprint_count: int = 2,
        max_daily_items: int = 5,
        exam_track: bool = True,
        project_track: bool = True,
    ) -> Dict[str, Any]:
        learner = self.create_learner(
            name=name,
            target=target,
            weekly_hours=weekly_hours,
            exam_track=exam_track,
            project_track=project_track,
        )
        learner_id = str(learner["learner_id"])
        plan = self.generate_learning_plan(learner_id=learner_id)
        backlog = self.create_sprint_backlog(project_name=project_name, sprint_count=sprint_count)
        daily_plan = self.create_daily_plan(
            backlog_id=str(backlog["backlog_id"]),
            max_items=max_daily_items,
        )

        flow_state = init_flow_state(
            learner_id=learner_id,
            project_name=project_name,
            plan_id=str(plan["plan_id"]),
            backlog_id=str(backlog["backlog_id"]),
            daily_plan_id=str(daily_plan["plan_id"]),
        )
        self.storage.save_flow_state(learner_id, flow_state)
        self.storage.append_event(
            {
                "event": "main_flow_backlog_bound",
                "learner_id": learner_id,
                "backlog_id": backlog["backlog_id"],
                "created_at": now_iso(),
            }
        )
        self.storage.append_event(
            {
                "event": "main_flow_daily_plan_bound",
                "learner_id": learner_id,
                "daily_plan_id": daily_plan["plan_id"],
                "created_at": now_iso(),
            }
        )
        self.storage.append_event(
            {
                "event": "main_product_flow_started",
                "learner_id": learner_id,
                "flow_id": flow_state["flow_id"],
                "created_at": now_iso(),
            }
        )
        return {
            "learner": learner,
            "learning_plan": plan,
            "backlog": backlog,
            "daily_plan": daily_plan,
            "flow": flow_state,
        }

    def get_main_product_flow(self, learner_id: str) -> Dict[str, Any]:
        state = self.storage.get_flow_state(learner_id)
        if state is None:
            raise ValueError(f"main flow not found for learner: {learner_id}")
        return state

    def advance_main_product_flow(
        self,
        learner_id: str,
        *,
        subject: str = "math",
        message: str = "我今天该先做哪些关键任务？",
        topic: str = "AI 教育系统效果评估",
        research_stage: str = "method",
        scores: List[Dict[str, float]] | None = None,
    ) -> Dict[str, Any]:
        state = self.get_main_product_flow(learner_id)
        stage = next_todo_stage(state)
        if stage is None:
            dashboard = self.learner_dashboard(learner_id)
            latest_state = self.get_main_product_flow(learner_id)
            return {
                "executed_stage": None,
                "message": "主产品流程已完成",
                "result": dashboard,
                "flow": latest_state,
            }

        if stage == "tutor":
            result = self.tutor_session(learner_id, subject=subject, message=message)
        elif stage == "mentor":
            result = self.mentor_session(learner_id, topic=topic, stage=research_stage)
        elif stage == "evaluation":
            eval_scores = scores or [
                {"subject": "math", "score": 80},
                {"subject": "english", "score": 78},
                {"subject": "research", "score": 72},
            ]
            result = self.submit_evaluation(learner_id, score_events=eval_scores)
        elif stage == "dashboard":
            result = self.learner_dashboard(learner_id)
        else:
            raise ValueError(f"cannot advance stage: {stage}")

        latest_state = self.get_main_product_flow(learner_id)
        return {"executed_stage": stage, "result": result, "flow": latest_state}

    def auto_advance_main_product_flow(self, learner_id: str) -> Dict[str, Any]:
        executed: List[Dict[str, Any]] = []
        while True:
            payload = self.advance_main_product_flow(learner_id)
            executed.append(
                {
                    "stage": payload.get("executed_stage"),
                    "progress": payload.get("flow", {}).get("progress"),
                }
            )
            if payload.get("executed_stage") is None:
                break
        return {"learner_id": learner_id, "steps": executed, "flow": self.get_main_product_flow(learner_id)}

    def get_product_flow_overview(self, learner_id: str) -> Dict[str, Any]:
        flow = self.get_main_product_flow(learner_id)
        dashboard = self.learner_dashboard(learner_id)
        backlog = self.get_sprint_backlog(str(flow["backlog_id"]))
        daily_plan = self.get_daily_plan(str(flow["daily_plan_id"]))
        backlog_progress = compute_backlog_progress(backlog)

        risk_flags: List[str] = []
        if flow["progress"]["rate"] < 0.5:
            risk_flags.append("主流程完成度低于 50%，需加速推进。")
        if backlog_progress["completion_rate"] < 0.2:
            risk_flags.append("Backlog 完成率偏低，需提升任务完结率。")
        if dashboard["dashboard"]["score_trend_index"] < 45:
            risk_flags.append("学习趋势分偏低，建议增加针对性训练。")

        recommendations: List[str] = []
        next_stage = flow.get("next_stage")
        if next_stage == "tutor":
            recommendations.append("优先完成一次学科导师会话，锁定今日核心题型。")
        elif next_stage == "mentor":
            recommendations.append("推进科研导师步骤，输出方法设计表。")
        elif next_stage == "evaluation":
            recommendations.append("提交阶段评估分数，更新掌握度模型。")
        elif next_stage == "dashboard":
            recommendations.append("查看仪表盘并复盘弱项，准备下一周期计划。")
        else:
            recommendations.append("主流程已完成，可进入下一轮目标设定。")

        return {
            "learner_id": learner_id,
            "flow_id": flow["flow_id"],
            "project_name": flow["project_name"],
            "progress": flow["progress"],
            "next_stage": next_stage,
            "dashboard": dashboard["dashboard"],
            "backlog_progress": backlog_progress,
            "daily_plan": {
                "plan_id": daily_plan["plan_id"],
                "day": daily_plan["day"],
                "item_count": len(daily_plan.get("items", [])),
                "milestones": daily_plan.get("milestones", []),
            },
            "risk_flags": risk_flags,
            "recommendations": recommendations,
        }

    def get_product_flow_events(self, learner_id: str, limit: int = 30) -> Dict[str, Any]:
        events = self.storage.list_events(learner_id=learner_id, limit=limit)
        return {"learner_id": learner_id, "count": len(events), "events": events}

    def register_user(
        self,
        *,
        name: str,
        email: str,
        password: str,
        target: str = "通用学习目标",
        weekly_hours: float = 8,
    ) -> Dict[str, Any]:
        email_norm = email.strip().lower()
        if "@" not in email_norm:
            raise ValueError("invalid email format")
        if len(password.strip()) < 6:
            raise ValueError("password must be at least 6 chars")
        if self.storage.find_user_by_email(email_norm) is not None:
            raise ValueError("email already registered")

        learner = self.create_learner(name=name, target=target, weekly_hours=weekly_hours)
        user = {
            "user_id": make_id("user"),
            "name": name.strip(),
            "email": email_norm,
            "password_hash": self._hash_password(password.strip()),
            "role": "learner",
            "plan": "FREE",
            "learner_id": learner["learner_id"],
            "created_at": now_iso(),
            "updated_at": now_iso(),
        }
        self.storage.save_user(user)

        session = {
            "token": make_id("sess"),
            "user_id": user["user_id"],
            "created_at": now_iso(),
        }
        self.storage.save_auth_session(session["token"], session)
        self.storage.append_event(
            {
                "event": "user_registered",
                "user_id": user["user_id"],
                "learner_id": learner["learner_id"],
                "created_at": now_iso(),
            }
        )
        return {"user": self._public_user(user), "session": session}

    def login_user(self, *, email: str, password: str) -> Dict[str, Any]:
        email_norm = email.strip().lower()
        user = self.storage.find_user_by_email(email_norm)
        if user is None:
            raise ValueError("invalid email or password")
        if user.get("password_hash") != self._hash_password(password.strip()):
            raise ValueError("invalid email or password")

        session = {
            "token": make_id("sess"),
            "user_id": user["user_id"],
            "created_at": now_iso(),
        }
        self.storage.save_auth_session(session["token"], session)
        self.storage.append_event(
            {
                "event": "user_login",
                "user_id": user["user_id"],
                "learner_id": user.get("learner_id"),
                "created_at": now_iso(),
            }
        )
        return {"user": self._public_user(user), "session": session}

    def get_user_profile(self, user_id: str) -> Dict[str, Any]:
        user = self._require_user(user_id)
        learner_id = str(user.get("learner_id", ""))
        learner = self.storage.get_learner(learner_id) if learner_id else None
        subscription = self.storage.latest_subscription(user_id)
        dashboard = None
        if learner_id and learner is not None:
            dashboard = self.learner_dashboard(learner_id)
        return {
            "user": self._public_user(user),
            "learner": learner,
            "dashboard": dashboard,
            "subscription": subscription,
        }

    def update_user_profile(
        self,
        *,
        user_id: str,
        name: str | None = None,
        target: str | None = None,
        weekly_hours: float | None = None,
    ) -> Dict[str, Any]:
        user = self._require_user(user_id)
        if name is not None and name.strip():
            user["name"] = name.strip()
        user["updated_at"] = now_iso()
        self.storage.save_user(user)

        learner_id = str(user.get("learner_id", ""))
        if learner_id:
            learner = self._require_learner(learner_id)
            if name is not None and name.strip():
                learner["name"] = name.strip()
            if target is not None and target.strip():
                learner["target"] = target.strip()
            if weekly_hours is not None:
                learner["weekly_hours"] = float(weekly_hours)
            learner["updated_at"] = now_iso()
            self.storage.save_learner(learner)

        self.storage.append_event(
            {
                "event": "user_profile_updated",
                "user_id": user_id,
                "learner_id": learner_id or None,
                "created_at": now_iso(),
            }
        )
        return self.get_user_profile(user_id)

    def get_learning_records(self, learner_id: str, limit: int = 50) -> Dict[str, Any]:
        learner = self._require_learner(learner_id)
        plans = self.storage.list_plans(learner_id)
        tutor_rows = self.storage.list_sessions(learner_id)
        mentor_rows = self.storage.list_mentor_sessions(learner_id)
        eval_rows = self.storage.list_evaluations(learner_id)
        events = self.storage.list_events(learner_id=learner_id, limit=limit)
        return {
            "learner": learner,
            "summary": {
                "plans": len(plans),
                "tutor_sessions": len(tutor_rows),
                "mentor_sessions": len(mentor_rows),
                "evaluations": len(eval_rows),
                "events": len(events),
            },
            "plans": plans[-5:],
            "tutor_sessions": tutor_rows[-10:],
            "mentor_sessions": mentor_rows[-10:],
            "evaluations": eval_rows[-10:],
            "events": events,
        }

    def list_subscription_plans(self) -> Dict[str, Any]:
        return {
            "plans": [
                {
                    "plan_code": "FREE",
                    "name": "Free",
                    "monthly_price": 0,
                    "features": ["基础学习流程", "每日任务管理"],
                },
                {
                    "plan_code": "PRO",
                    "name": "Pro",
                    "monthly_price": 49,
                    "features": ["完整双轨学习", "科研导师增强", "个性化复盘"],
                },
                {
                    "plan_code": "MAX",
                    "name": "Max",
                    "monthly_price": 99,
                    "features": ["进阶策略", "学习运营报告", "优先支持"],
                },
            ]
        }

    def create_subscription_checkout(
        self,
        *,
        user_id: str,
        plan_code: str,
        billing_cycle: str = "monthly",
    ) -> Dict[str, Any]:
        user = self._require_user(user_id)
        plans = {row["plan_code"]: row for row in self.list_subscription_plans()["plans"]}
        plan = plans.get(plan_code.upper())
        if plan is None:
            raise ValueError(f"invalid plan code: {plan_code}")

        cycle = billing_cycle.strip().lower()
        if cycle not in {"monthly", "yearly"}:
            raise ValueError("billing_cycle must be monthly or yearly")

        monthly = int(plan["monthly_price"])
        amount = monthly if cycle == "monthly" else int(monthly * 10)
        order = {
            "order_id": make_id("order"),
            "user_id": user_id,
            "plan_code": plan["plan_code"],
            "billing_cycle": cycle,
            "amount": amount,
            "status": "pending",
            "created_at": now_iso(),
            "payment_url": f"https://pay.example.com/checkout/{make_id('pay')}",
        }
        self.storage.save_subscription(user_id, order)
        self.storage.append_event(
            {
                "event": "subscription_checkout_created",
                "user_id": user_id,
                "learner_id": user.get("learner_id"),
                "order_id": order["order_id"],
                "created_at": now_iso(),
            }
        )
        return order

    def activate_subscription(self, *, user_id: str, order_id: str) -> Dict[str, Any]:
        user = self._require_user(user_id)
        rows = self.storage.list_subscriptions(user_id)
        target = None
        for row in rows:
            if str(row.get("order_id")) == order_id:
                target = dict(row)
                break
        if target is None:
            raise ValueError(f"subscription order not found: {order_id}")

        target["status"] = "active"
        target["activated_at"] = now_iso()
        self.storage.update_subscription(user_id, order_id, target)

        user["plan"] = target["plan_code"]
        user["updated_at"] = now_iso()
        self.storage.save_user(user)
        self.storage.append_event(
            {
                "event": "subscription_activated",
                "user_id": user_id,
                "learner_id": user.get("learner_id"),
                "order_id": order_id,
                "created_at": now_iso(),
            }
        )
        return {"subscription": target, "user": self._public_user(user)}
