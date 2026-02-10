export interface FlowStage {
  id: string;
  title: string;
  status: "todo" | "done";
  updated_at: string;
}

export interface FlowProgress {
  completed: number;
  total: number;
  rate: number;
}

export interface ProductFlowState {
  flow_id: string;
  learner_id: string;
  project_name: string;
  plan_id: string;
  backlog_id: string;
  daily_plan_id: string;
  stages: FlowStage[];
  progress: FlowProgress;
  next_stage: string | null;
  created_at: string;
  updated_at: string;
}

export interface ProductFlowOverview {
  learner_id: string;
  flow_id: string;
  project_name: string;
  progress: FlowProgress;
  next_stage: string | null;
  dashboard: {
    mastery: Record<string, number>;
    plan_task_count: number;
    completed_count: number;
    completion_rate: number;
    score_trend_index: number;
  };
  backlog_progress: {
    total_items: number;
    done_items: number;
    doing_items: number;
    todo_items: number;
    completion_rate: number;
  };
  daily_plan: {
    plan_id: string;
    day: string;
    item_count: number;
    milestones: Array<{ milestone_id: string; title: string; expected_items: number }>;
  };
  risk_flags: string[];
  recommendations: string[];
}

export interface ProductFlowEvents {
  learner_id: string;
  count: number;
  events: Array<Record<string, unknown>>;
}
