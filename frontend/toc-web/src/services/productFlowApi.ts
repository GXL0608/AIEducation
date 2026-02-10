import { http } from "@/services/http";
import type { ProductFlowEvents, ProductFlowOverview, ProductFlowState } from "@/types/api";

interface StartPayload {
  name: string;
  target: string;
  weekly_hours: number;
  project_name: string;
  sprint_count: number;
  max_daily_items: number;
  exam_track: boolean;
  project_track: boolean;
}

interface AdvancePayload {
  learner_id: string;
  subject: string;
  message: string;
  topic: string;
  research_stage: string;
  scores: Array<{ subject: string; score: number }>;
}

export async function startProductFlow(payload: StartPayload) {
  return http<{
    learner: { learner_id: string; name: string };
    flow: ProductFlowState;
    backlog: { backlog_id: string };
    daily_plan: { plan_id: string };
  }>("/api/v1/product-flow/start", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function getProductFlow(learnerId: string) {
  return http<ProductFlowState>(`/api/v1/product-flow/${learnerId}`);
}

export async function getProductFlowOverview(learnerId: string) {
  return http<ProductFlowOverview>(`/api/v1/product-flow/${learnerId}/overview`);
}

export async function getProductFlowEvents(learnerId: string) {
  return http<ProductFlowEvents>(`/api/v1/product-flow/${learnerId}/events`);
}

export async function advanceProductFlow(payload: AdvancePayload) {
  return http<{ executed_stage: string | null; flow: ProductFlowState; result: unknown }>(
    "/api/v1/product-flow/advance",
    {
      method: "POST",
      body: JSON.stringify(payload),
    },
  );
}

export async function advanceProductFlowAuto(learnerId: string) {
  return http<{ steps: Array<{ stage: string | null }>; flow: ProductFlowState }>(
    "/api/v1/product-flow/advance-auto",
    {
      method: "POST",
      body: JSON.stringify({ learner_id: learnerId }),
    },
  );
}

export async function tutorSession(payload: {
  learner_id: string;
  subject: string;
  message: string;
}) {
  return http<{ reply: string; next_action: string }>("/api/v1/tutor/session", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function mentorSession(payload: {
  learner_id: string;
  topic: string;
  stage: string;
}) {
  return http<{ guidance: string; deliverable: string }>("/api/v1/research/mentor", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function submitEvaluation(payload: {
  learner_id: string;
  scores: Array<{ subject: string; score: number }>;
}) {
  return http<{ mastery: Record<string, number> }>("/api/v1/evaluation/submit", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function getDashboard(learnerId: string) {
  return http<{
    learner_id: string;
    dashboard: {
      mastery: Record<string, number>;
      completion_rate: number;
      score_trend_index: number;
    };
  }>(`/api/v1/dashboard/${learnerId}`);
}
