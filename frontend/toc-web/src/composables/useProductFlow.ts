import { ref } from "vue";
import { ElMessage } from "element-plus";
import type { ProductFlowEvents, ProductFlowOverview, ProductFlowState } from "@/types/api";
import {
  advanceProductFlow,
  advanceProductFlowAuto,
  getProductFlow,
  getProductFlowEvents,
  getProductFlowOverview,
  startProductFlow,
} from "@/services/productFlowApi";
import { useLearnerSession } from "@/composables/useLearnerSession";

export function useProductFlow() {
  const { learnerId, setLearnerId } = useLearnerSession();
  const flow = ref<ProductFlowState | null>(null);
  const overview = ref<ProductFlowOverview | null>(null);
  const events = ref<ProductFlowEvents | null>(null);
  const loading = ref(false);

  async function refreshFlow() {
    if (!learnerId.value) return;
    loading.value = true;
    try {
      const [f, o, e] = await Promise.all([
        getProductFlow(learnerId.value),
        getProductFlowOverview(learnerId.value),
        getProductFlowEvents(learnerId.value),
      ]);
      flow.value = f;
      overview.value = o;
      events.value = e;
    } finally {
      loading.value = false;
    }
  }

  async function start(payload: {
    name: string;
    target: string;
    weekly_hours: number;
    project_name: string;
    sprint_count: number;
    max_daily_items: number;
    exam_track: boolean;
    project_track: boolean;
  }) {
    loading.value = true;
    try {
      const result = await startProductFlow(payload);
      setLearnerId(result.learner.learner_id);
      await refreshFlow();
      ElMessage.success("主流程初始化完成");
      return result;
    } finally {
      loading.value = false;
    }
  }

  async function advance(payload: {
    subject: string;
    message: string;
    topic: string;
    research_stage: string;
    scores: Array<{ subject: string; score: number }>;
  }) {
    if (!learnerId.value) {
      ElMessage.warning("请先初始化主流程");
      return null;
    }
    loading.value = true;
    try {
      const result = await advanceProductFlow({
        learner_id: learnerId.value,
        ...payload,
      });
      await refreshFlow();
      if (result.executed_stage) {
        ElMessage.success(`已推进阶段：${result.executed_stage}`);
      } else {
        ElMessage.success("流程已完成");
      }
      return result;
    } finally {
      loading.value = false;
    }
  }

  async function autoAdvance() {
    if (!learnerId.value) {
      ElMessage.warning("请先初始化主流程");
      return null;
    }
    loading.value = true;
    try {
      const result = await advanceProductFlowAuto(learnerId.value);
      await refreshFlow();
      ElMessage.success(`自动推进完成，共执行 ${result.steps.length} 步`);
      return result;
    } finally {
      loading.value = false;
    }
  }

  return {
    learnerId,
    flow,
    overview,
    events,
    loading,
    start,
    advance,
    autoAdvance,
    refreshFlow,
  };
}
