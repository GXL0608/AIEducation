import { http } from "@/services/http";

export async function registerAccount(payload: {
  name: string;
  email: string;
  password: string;
  target: string;
  weekly_hours: number;
}) {
  return http<{
    user: {
      user_id: string;
      name: string;
      email: string;
      learner_id: string;
      plan: string;
    };
    session: { token: string; user_id: string };
  }>("/api/v1/auth/register", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function loginAccount(payload: { email: string; password: string }) {
  return http<{
    user: {
      user_id: string;
      name: string;
      email: string;
      learner_id: string;
      plan: string;
    };
    session: { token: string; user_id: string };
  }>("/api/v1/auth/login", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function getAccountProfile(userId: string) {
  return http<{
    user: Record<string, unknown>;
    learner: Record<string, unknown> | null;
    dashboard: Record<string, unknown> | null;
    subscription: Record<string, unknown> | null;
  }>(`/api/v1/auth/profile/${userId}`);
}

export async function updateAccountProfile(payload: {
  user_id: string;
  name?: string;
  target?: string;
  weekly_hours?: number;
}) {
  return http<{
    user: Record<string, unknown>;
    learner: Record<string, unknown> | null;
  }>("/api/v1/auth/profile/update", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function getLearningRecords(learnerId: string) {
  return http<{
    learner: Record<string, unknown>;
    summary: Record<string, unknown>;
    events: Array<Record<string, unknown>>;
    tutor_sessions: Array<Record<string, unknown>>;
    mentor_sessions: Array<Record<string, unknown>>;
    evaluations: Array<Record<string, unknown>>;
  }>(`/api/v1/records/${learnerId}`);
}

export async function getSubscriptionPlans() {
  return http<{
    plans: Array<{
      plan_code: string;
      name: string;
      monthly_price: number;
      features: string[];
    }>;
  }>("/api/v1/subscription/plans");
}

export async function createSubscriptionCheckout(payload: {
  user_id: string;
  plan_code: string;
  billing_cycle: "monthly" | "yearly";
}) {
  return http<{
    order_id: string;
    plan_code: string;
    amount: number;
    status: string;
    payment_url: string;
  }>("/api/v1/subscription/checkout", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function activateSubscription(payload: { user_id: string; order_id: string }) {
  return http<{
    subscription: Record<string, unknown>;
    user: Record<string, unknown>;
  }>("/api/v1/subscription/activate", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
