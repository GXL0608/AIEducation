import tempfile
import unittest
from pathlib import Path

from aiedu.engine import AIEducationEngine


class TestAIEducationEngine(unittest.TestCase):
    def test_full_learning_loop(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            engine = AIEducationEngine(data_dir=Path(tmp))
            learner = engine.create_learner(
                name="Alice",
                target="高考提分 + 科研入门",
                weekly_hours=12,
            )
            learner_id = str(learner["learner_id"])

            plan = engine.generate_learning_plan(learner_id=learner_id)
            self.assertGreaterEqual(len(plan["tasks"]), 6)

            tutor = engine.tutor_session(learner_id=learner_id, subject="math", message="函数怎么学？")
            self.assertIn("数学导师建议", tutor["reply"])

            mentor = engine.mentor_session(learner_id=learner_id, topic="个性化学习", stage="method")
            self.assertIn("科研导师建议", mentor["guidance"])

            eval_result = engine.submit_evaluation(
                learner_id=learner_id,
                score_events=[
                    {"subject": "math", "score": 86},
                    {"subject": "english", "score": 78},
                ],
            )
            self.assertIn("mastery", eval_result)

            dashboard = engine.learner_dashboard(learner_id=learner_id)
            self.assertEqual(dashboard["learner_id"], learner_id)
            self.assertIn("dashboard", dashboard)

    def test_review_gate_rejects_missing_checks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            engine = AIEducationEngine(data_dir=Path(tmp))
            decision = engine.review_gate_check(
                release_id="release_1",
                checks=[{"name": "tests_passed", "status": True}],
            )
            self.assertEqual(decision["status"], "rejected")
            self.assertGreater(len(decision["findings"]), 0)

    def test_team_build_and_backlog(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            engine = AIEducationEngine(data_dir=Path(tmp))

            run = engine.create_team_build_run(
                project_name="AI 教育系统",
                objective="通过审查并交付 MVP",
                checks={
                    "tests_passed": True,
                    "p0_closed": False,
                    "rollback_ready": False,
                    "observability_ready": True,
                },
                max_rounds=2,
            )
            self.assertIn("run_id", run)
            self.assertGreaterEqual(len(run["rounds"]), 1)

            loaded_run = engine.get_team_build_run(str(run["run_id"]))
            self.assertEqual(loaded_run["run_id"], run["run_id"])
            self.assertIn(loaded_run["final_status"], {"approved", "rejected"})

            backlog = engine.create_sprint_backlog(project_name="AI 教育系统", sprint_count=2)
            self.assertIn("backlog_id", backlog)
            self.assertGreater(len(backlog["items"]), 0)

            loaded_backlog = engine.get_sprint_backlog(str(backlog["backlog_id"]))
            self.assertEqual(loaded_backlog["backlog_id"], backlog["backlog_id"])

            first_item = loaded_backlog["items"][0]
            update = engine.update_backlog_item_status(
                backlog_id=str(backlog["backlog_id"]),
                item_id=str(first_item["item_id"]),
                status="doing",
            )
            self.assertEqual(update["status"], "doing")
            self.assertIn("progress", update)

            day_plan = engine.create_daily_plan(backlog_id=str(backlog["backlog_id"]), day="2026-02-10", max_items=4)
            self.assertEqual(day_plan["day"], "2026-02-10")
            self.assertLessEqual(len(day_plan["items"]), 4)

            loaded_day_plan = engine.get_daily_plan(str(day_plan["plan_id"]))
            self.assertEqual(loaded_day_plan["plan_id"], day_plan["plan_id"])

    def test_main_product_flow_guided_steps(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            engine = AIEducationEngine(data_dir=Path(tmp))
            start_payload = engine.start_main_product_flow(
                name="FlowUser",
                target="主流程闭环验证",
                weekly_hours=9,
                project_name="主流程项目",
                sprint_count=2,
                max_daily_items=4,
            )
            learner_id = str(start_payload["learner"]["learner_id"])
            flow = engine.get_main_product_flow(learner_id)
            self.assertEqual(flow["progress"]["completed"], 4)

            step1 = engine.advance_main_product_flow(learner_id)
            self.assertEqual(step1["executed_stage"], "tutor")
            step2 = engine.advance_main_product_flow(learner_id)
            self.assertEqual(step2["executed_stage"], "mentor")
            step3 = engine.advance_main_product_flow(learner_id)
            self.assertEqual(step3["executed_stage"], "evaluation")
            step4 = engine.advance_main_product_flow(learner_id)
            self.assertEqual(step4["executed_stage"], "dashboard")

            final_flow = engine.get_main_product_flow(learner_id)
            self.assertEqual(final_flow["progress"]["rate"], 1.0)

    def test_main_product_flow_overview_and_events(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            engine = AIEducationEngine(data_dir=Path(tmp))
            started = engine.start_main_product_flow(
                name="OverviewUser",
                target="产品化流程验证",
                weekly_hours=8,
                project_name="主流程总览项目",
            )
            learner_id = str(started["learner"]["learner_id"])
            overview = engine.get_product_flow_overview(learner_id)
            self.assertEqual(overview["learner_id"], learner_id)
            self.assertIn("risk_flags", overview)
            self.assertIn("recommendations", overview)

            events = engine.get_product_flow_events(learner_id, limit=10)
            self.assertEqual(events["learner_id"], learner_id)
            self.assertGreater(events["count"], 0)

            auto = engine.auto_advance_main_product_flow(learner_id)
            self.assertEqual(auto["flow"]["progress"]["rate"], 1.0)

    def test_user_auth_profile_subscription_records(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            engine = AIEducationEngine(data_dir=Path(tmp))
            registered = engine.register_user(
                name="ToC User",
                email="toc@example.com",
                password="secret123",
                target="提分目标",
                weekly_hours=10,
            )
            user_id = registered["user"]["user_id"]
            learner_id = registered["user"]["learner_id"]

            logged = engine.login_user(email="toc@example.com", password="secret123")
            self.assertEqual(logged["user"]["user_id"], user_id)

            profile = engine.get_user_profile(user_id)
            self.assertEqual(profile["user"]["email"], "toc@example.com")
            self.assertIsNotNone(profile["learner"])

            updated = engine.update_user_profile(
                user_id=user_id,
                name="ToC User Updated",
                target="新目标",
                weekly_hours=12,
            )
            self.assertEqual(updated["user"]["name"], "ToC User Updated")

            plans = engine.list_subscription_plans()
            self.assertGreaterEqual(len(plans["plans"]), 3)

            checkout = engine.create_subscription_checkout(
                user_id=user_id,
                plan_code="PRO",
                billing_cycle="monthly",
            )
            activated = engine.activate_subscription(user_id=user_id, order_id=checkout["order_id"])
            self.assertEqual(activated["subscription"]["status"], "active")
            self.assertEqual(activated["user"]["plan"], "PRO")

            records = engine.get_learning_records(learner_id)
            self.assertEqual(records["learner"]["learner_id"], learner_id)


if __name__ == "__main__":
    unittest.main()
