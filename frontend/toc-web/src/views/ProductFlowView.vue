<script setup lang="ts">
import { computed, onMounted, reactive } from "vue";
import { ElMessage } from "element-plus";
import TocLayout from "@/layouts/TocLayout.vue";
import { useProductFlow } from "@/composables/useProductFlow";
import { useLearnerSession } from "@/composables/useLearnerSession";

const { learnerId } = useLearnerSession();
const { flow, overview, events, loading, start, advance, autoAdvance, refreshFlow } = useProductFlow();

const startForm = reactive({
  name: "张三",
  target: "高考提分 + 科研能力提升",
  weekly_hours: 12,
  project_name: "ToC 主流程项目",
  sprint_count: 2,
  max_daily_items: 5,
  exam_track: true,
  project_track: true,
});

const advanceForm = reactive({
  subject: "math",
  message: "我今天优先练什么题型？",
  topic: "AI 导师系统效果评估",
  research_stage: "method",
  score_math: 82,
  score_english: 78,
  score_research: 74,
});

const progressPercent = computed(() => {
  if (!overview.value) return 0;
  return Math.round((overview.value.progress.rate || 0) * 100);
});

const masteryRows = computed(() => {
  const data = overview.value?.dashboard.mastery || {};
  return Object.keys(data).map((key) => ({
    subject: key,
    value: Math.round((data[key] || 0) * 100),
  }));
});

async function startFlow() {
  try {
    await start(startForm);
  } catch (err) {
    ElMessage.error((err as Error).message);
  }
}

async function loadByLearnerId() {
  if (!learnerId.value) {
    ElMessage.warning("请先输入学习者 ID");
    return;
  }
  try {
    await refreshFlow();
  } catch (err) {
    ElMessage.error((err as Error).message);
  }
}

async function runNextStage() {
  if (!learnerId.value) {
    ElMessage.warning("请先启动主流程");
    return;
  }
  try {
    await advance({
      subject: advanceForm.subject,
      message: advanceForm.message,
      topic: advanceForm.topic,
      research_stage: advanceForm.research_stage,
      scores: [
        { subject: "math", score: Number(advanceForm.score_math) },
        { subject: "english", score: Number(advanceForm.score_english) },
        { subject: "research", score: Number(advanceForm.score_research) },
      ],
    });
  } catch (err) {
    ElMessage.error((err as Error).message);
  }
}

async function runAuto() {
  if (!learnerId.value) {
    ElMessage.warning("请先启动主流程");
    return;
  }
  try {
    await autoAdvance();
  } catch (err) {
    ElMessage.error((err as Error).message);
  }
}

onMounted(async () => {
  if (learnerId.value) {
    await refreshFlow();
  }
});
</script>

<template>
  <TocLayout>
    <section class="toc-card section">
      <div class="section-head">
        <div>
          <h1 class="toc-title">主流程驾驶舱</h1>
          <p class="toc-subtitle">这不是 demo 控制台，而是面向 ToC 用户的连续学习流程入口。</p>
        </div>
        <div class="learner-box">
          <el-input v-model="learnerId" placeholder="学习者 ID" clearable />
          <el-button @click="loadByLearnerId">载入</el-button>
        </div>
      </div>

      <div class="toc-grid cols-2">
        <el-card shadow="never" class="form-card">
          <template #header>流程初始化</template>
          <el-form label-position="top">
            <el-form-item label="姓名"><el-input v-model="startForm.name" /></el-form-item>
            <el-form-item label="目标"><el-input v-model="startForm.target" /></el-form-item>
            <div class="row">
              <el-form-item label="每周学习小时">
                <el-input-number v-model="startForm.weekly_hours" :min="1" :max="80" />
              </el-form-item>
              <el-form-item label="Sprint 数">
                <el-input-number v-model="startForm.sprint_count" :min="1" :max="8" />
              </el-form-item>
              <el-form-item label="每日任务上限">
                <el-input-number v-model="startForm.max_daily_items" :min="1" :max="20" />
              </el-form-item>
            </div>
            <el-form-item label="项目名"><el-input v-model="startForm.project_name" /></el-form-item>
            <el-button type="primary" :loading="loading" @click="startFlow">一键启动主流程</el-button>
          </el-form>
        </el-card>

        <el-card shadow="never" class="form-card">
          <template #header>流程推进</template>
          <el-form label-position="top">
            <div class="row">
              <el-form-item label="学科">
                <el-select v-model="advanceForm.subject">
                  <el-option label="math" value="math" />
                  <el-option label="english" value="english" />
                </el-select>
              </el-form-item>
              <el-form-item label="科研阶段">
                <el-select v-model="advanceForm.research_stage">
                  <el-option label="problem" value="problem" />
                  <el-option label="literature" value="literature" />
                  <el-option label="method" value="method" />
                  <el-option label="writing" value="writing" />
                </el-select>
              </el-form-item>
            </div>
            <el-form-item label="学科提问"><el-input v-model="advanceForm.message" /></el-form-item>
            <el-form-item label="科研主题"><el-input v-model="advanceForm.topic" /></el-form-item>
            <div class="row">
              <el-form-item label="数学分"><el-input-number v-model="advanceForm.score_math" :min="0" :max="100" /></el-form-item>
              <el-form-item label="英语分"><el-input-number v-model="advanceForm.score_english" :min="0" :max="100" /></el-form-item>
              <el-form-item label="科研分"><el-input-number v-model="advanceForm.score_research" :min="0" :max="100" /></el-form-item>
            </div>
            <div class="buttons">
              <el-button type="primary" :loading="loading" @click="runNextStage">推进一步</el-button>
              <el-button type="success" plain :loading="loading" @click="runAuto">自动推进完成</el-button>
            </div>
          </el-form>
        </el-card>
      </div>
    </section>

    <section class="toc-grid cols-3 metrics">
      <el-card shadow="never" class="toc-card">
        <template #header>流程完成率</template>
        <p class="kpi-value">{{ progressPercent }}%</p>
        <el-progress :percentage="progressPercent" :stroke-width="12" :show-text="false" />
      </el-card>
      <el-card shadow="never" class="toc-card">
        <template #header>下一阶段</template>
        <p class="kpi-value">{{ overview?.next_stage || "completed" }}</p>
        <p class="toc-subtitle">流程推进会自动根据阶段执行对应动作。</p>
      </el-card>
      <el-card shadow="never" class="toc-card">
        <template #header>学习趋势分</template>
        <p class="kpi-value">{{ overview?.dashboard.score_trend_index ?? "--" }}</p>
        <p class="toc-subtitle">
          Backlog 完成率 {{ Math.round((overview?.backlog_progress.completion_rate || 0) * 100) }}%
        </p>
      </el-card>
    </section>

    <section class="toc-grid cols-2 body">
      <el-card shadow="never" class="toc-card">
        <template #header>阶段与风险</template>
        <div class="stage-list">
          <div
            v-for="item in flow?.stages || []"
            :key="item.id"
            class="stage-item"
            :class="`stage-${item.status}`"
          >
            <span>{{ item.title }}</span>
            <strong>{{ item.status }}</strong>
          </div>
        </div>
        <el-divider />
        <h4>风险提示</h4>
        <el-empty v-if="!overview?.risk_flags?.length" description="当前无高风险项" />
        <el-alert
          v-for="(risk, idx) in overview?.risk_flags || []"
          :key="idx"
          :title="risk"
          type="warning"
          show-icon
          :closable="false"
          class="mb"
        />
        <h4>下一步建议</h4>
        <el-tag
          v-for="(tip, idx) in overview?.recommendations || []"
          :key="idx"
          type="success"
          effect="light"
          class="mr mb"
        >
          {{ tip }}
        </el-tag>
      </el-card>

      <el-card shadow="never" class="toc-card">
        <template #header>事件时间线</template>
        <el-timeline>
          <el-timeline-item
            v-for="(evt, idx) in events?.events?.slice().reverse() || []"
            :key="idx"
            :timestamp="String(evt.created_at || '')"
            placement="top"
          >
            <span class="event-pill">{{ String(evt.event || "event") }}</span>
            <div class="event-body">
              {{ JSON.stringify(evt) }}
            </div>
          </el-timeline-item>
        </el-timeline>
      </el-card>
    </section>

    <section class="toc-grid cols-2 body">
      <el-card shadow="never" class="toc-card">
        <template #header>掌握度雷达（数值）</template>
        <el-table :data="masteryRows" size="small">
          <el-table-column prop="subject" label="学科" min-width="120" />
          <el-table-column prop="value" label="掌握度%" min-width="120" />
        </el-table>
      </el-card>
      <el-card shadow="never" class="toc-card">
        <template #header>流程上下文</template>
        <pre>{{ JSON.stringify({ learnerId, flow, overview }, null, 2) }}</pre>
      </el-card>
    </section>
  </TocLayout>
</template>

<style scoped>
.section {
  padding: 16px;
}

.section-head {
  display: flex;
  justify-content: space-between;
  gap: 14px;
  margin-bottom: 14px;
}

.learner-box {
  min-width: 280px;
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 8px;
}

.form-card {
  border-radius: 12px;
}

.row {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
}

.buttons {
  display: flex;
  gap: 10px;
}

.metrics,
.body {
  margin-top: 14px;
}

.stage-list {
  display: grid;
  gap: 8px;
}

.stage-item {
  display: flex;
  justify-content: space-between;
  border: 1px solid var(--toc-line);
  border-radius: 10px;
  padding: 8px 10px;
}

.stage-done {
  background: #ebfff6;
  border-color: #9ad6bd;
}

.stage-todo {
  background: #fff9ee;
  border-color: #e8cf99;
}

.event-body {
  margin-top: 6px;
  font-size: 12px;
  opacity: 0.84;
  word-break: break-all;
}

.mb {
  margin-bottom: 8px;
}

.mr {
  margin-right: 8px;
}

pre {
  margin: 0;
  font-size: 12px;
  max-height: 280px;
  overflow: auto;
}

@media (max-width: 980px) {
  .section-head {
    flex-direction: column;
  }

  .learner-box {
    min-width: 0;
  }

  .row {
    grid-template-columns: 1fr;
  }

  .buttons {
    flex-direction: column;
  }
}
</style>
