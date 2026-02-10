import tempfile
import unittest
from pathlib import Path

from aiedu.engine import AIEducationEngine
from backend.api_server import handle_api_request


class TestAPIServer(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = Path(__file__).resolve().parent.parent

    def test_end_to_end_api_dispatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            engine = AIEducationEngine(data_dir=Path(tmp))

            health_status, health = handle_api_request(engine, "GET", "/api/v1/health", {})
            self.assertEqual(health_status, 200)
            self.assertEqual(health["status"], "ok")

            learner_status, learner = handle_api_request(
                engine,
                "POST",
                "/api/v1/learners",
                {"name": "Bob", "target": "英语提分", "weekly_hours": 8},
            )
            self.assertEqual(learner_status, 201)
            learner_id = learner["learner_id"]

            plan_status, plan = handle_api_request(
                engine,
                "POST",
                "/api/v1/learning-plan/generate",
                {"learner_id": learner_id},
            )
            self.assertEqual(plan_status, 200)
            self.assertEqual(plan["learner_id"], learner_id)

            tutor_status, tutor = handle_api_request(
                engine,
                "POST",
                "/api/v1/tutor/session",
                {"learner_id": learner_id, "subject": "english", "message": "阅读总错怎么办"},
            )
            self.assertEqual(tutor_status, 200)
            self.assertIn("next_action", tutor)

            review_status, review = handle_api_request(
                engine,
                "POST",
                "/api/v1/review/gate-check",
                {
                    "release_id": "release_001",
                    "checks": [
                        {"name": "tests_passed", "status": True},
                        {"name": "p0_closed", "status": True},
                        {"name": "rollback_ready", "status": True},
                        {"name": "observability_ready", "status": True},
                    ],
                },
            )
            self.assertEqual(review_status, 200)
            self.assertEqual(review["status"], "approved")

            dashboard_status, dashboard = handle_api_request(
                engine,
                "GET",
                f"/api/v1/dashboard/{learner_id}",
                {},
            )
            self.assertEqual(dashboard_status, 200)
            self.assertEqual(dashboard["learner_id"], learner_id)

            run_status, run = handle_api_request(
                engine,
                "POST",
                "/api/v1/system/build-run",
                {
                    "project_name": "AI 教育系统",
                    "objective": "端到端交付",
                    "checks": {
                        "tests_passed": True,
                        "p0_closed": True,
                        "rollback_ready": True,
                        "observability_ready": True,
                    },
                    "max_rounds": 2,
                },
            )
            self.assertEqual(run_status, 200)
            run_id = run["run_id"]

            run_get_status, run_detail = handle_api_request(
                engine,
                "GET",
                f"/api/v1/system/build-run/{run_id}",
                {},
            )
            self.assertEqual(run_get_status, 200)
            self.assertEqual(run_detail["run_id"], run_id)

            backlog_status, backlog = handle_api_request(
                engine,
                "POST",
                "/api/v1/system/backlog/generate",
                {"project_name": "AI 教育系统", "sprint_count": 2},
            )
            self.assertEqual(backlog_status, 200)
            backlog_id = backlog["backlog_id"]

            backlog_get_status, backlog_detail = handle_api_request(
                engine,
                "GET",
                f"/api/v1/system/backlog/{backlog_id}",
                {},
            )
            self.assertEqual(backlog_get_status, 200)
            self.assertEqual(backlog_detail["backlog_id"], backlog_id)

            first_item = backlog_detail["items"][0]
            status_update_code, status_update = handle_api_request(
                engine,
                "POST",
                "/api/v1/system/backlog/item-status",
                {
                    "backlog_id": backlog_id,
                    "item_id": first_item["item_id"],
                    "status": "doing",
                },
            )
            self.assertEqual(status_update_code, 200)
            self.assertEqual(status_update["status"], "doing")

            daily_create_code, daily_plan = handle_api_request(
                engine,
                "POST",
                "/api/v1/system/daily-plan/create",
                {
                    "backlog_id": backlog_id,
                    "day": "2026-02-11",
                    "max_items": 3,
                },
            )
            self.assertEqual(daily_create_code, 200)
            plan_id = daily_plan["plan_id"]

            daily_get_code, daily_get = handle_api_request(
                engine,
                "GET",
                f"/api/v1/system/daily-plan/{plan_id}",
                {},
            )
            self.assertEqual(daily_get_code, 200)
            self.assertEqual(daily_get["plan_id"], plan_id)

            flow_start_code, flow_start = handle_api_request(
                engine,
                "POST",
                "/api/v1/product-flow/start",
                {
                    "name": "FlowUser",
                    "target": "主流程验证",
                    "weekly_hours": 10,
                    "project_name": "主流程项目",
                    "sprint_count": 2,
                    "max_daily_items": 4,
                },
            )
            self.assertEqual(flow_start_code, 200)
            flow_learner_id = flow_start["learner"]["learner_id"]

            flow_get_code, flow_get = handle_api_request(
                engine,
                "GET",
                f"/api/v1/product-flow/{flow_learner_id}",
                {},
            )
            self.assertEqual(flow_get_code, 200)
            self.assertEqual(flow_get["learner_id"], flow_learner_id)

            flow_adv_code, flow_adv = handle_api_request(
                engine,
                "POST",
                "/api/v1/product-flow/advance",
                {"learner_id": flow_learner_id},
            )
            self.assertEqual(flow_adv_code, 200)
            self.assertIn("executed_stage", flow_adv)

            flow_overview_code, flow_overview = handle_api_request(
                engine,
                "GET",
                f"/api/v1/product-flow/{flow_learner_id}/overview",
                {},
            )
            self.assertEqual(flow_overview_code, 200)
            self.assertEqual(flow_overview["learner_id"], flow_learner_id)

            flow_events_code, flow_events = handle_api_request(
                engine,
                "GET",
                f"/api/v1/product-flow/{flow_learner_id}/events",
                {},
            )
            self.assertEqual(flow_events_code, 200)
            self.assertGreaterEqual(flow_events["count"], 1)

            flow_auto_code, flow_auto = handle_api_request(
                engine,
                "POST",
                "/api/v1/product-flow/advance-auto",
                {"learner_id": flow_learner_id},
            )
            self.assertEqual(flow_auto_code, 200)
            self.assertEqual(flow_auto["flow"]["progress"]["rate"], 1.0)

            auth_reg_code, auth_reg = handle_api_request(
                engine,
                "POST",
                "/api/v1/auth/register",
                {
                    "name": "Api User",
                    "email": "api@example.com",
                    "password": "secret123",
                    "target": "API目标",
                    "weekly_hours": 9,
                },
            )
            self.assertEqual(auth_reg_code, 201)
            user_id = auth_reg["user"]["user_id"]
            learner_id = auth_reg["user"]["learner_id"]

            auth_login_code, auth_login = handle_api_request(
                engine,
                "POST",
                "/api/v1/auth/login",
                {"email": "api@example.com", "password": "secret123"},
            )
            self.assertEqual(auth_login_code, 200)
            self.assertEqual(auth_login["user"]["user_id"], user_id)

            profile_get_code, profile_get = handle_api_request(
                engine,
                "GET",
                f"/api/v1/auth/profile/{user_id}",
                {},
            )
            self.assertEqual(profile_get_code, 200)
            self.assertEqual(profile_get["user"]["user_id"], user_id)

            profile_update_code, profile_update = handle_api_request(
                engine,
                "POST",
                "/api/v1/auth/profile/update",
                {"user_id": user_id, "name": "Api User Updated", "target": "更新目标"},
            )
            self.assertEqual(profile_update_code, 200)
            self.assertEqual(profile_update["user"]["name"], "Api User Updated")

            plans_code, plans = handle_api_request(engine, "GET", "/api/v1/subscription/plans", {})
            self.assertEqual(plans_code, 200)
            self.assertGreaterEqual(len(plans["plans"]), 3)

            checkout_code, checkout = handle_api_request(
                engine,
                "POST",
                "/api/v1/subscription/checkout",
                {"user_id": user_id, "plan_code": "PRO", "billing_cycle": "monthly"},
            )
            self.assertEqual(checkout_code, 200)

            activate_code, activate = handle_api_request(
                engine,
                "POST",
                "/api/v1/subscription/activate",
                {"user_id": user_id, "order_id": checkout["order_id"]},
            )
            self.assertEqual(activate_code, 200)
            self.assertEqual(activate["subscription"]["status"], "active")

            records_code, records = handle_api_request(
                engine,
                "GET",
                f"/api/v1/records/{learner_id}",
                {},
            )
            self.assertEqual(records_code, 200)
            self.assertEqual(records["learner"]["learner_id"], learner_id)


if __name__ == "__main__":
    unittest.main()
