<script setup lang="ts">
import { reactive, ref } from "vue";
import { ElMessage } from "element-plus";
import TocLayout from "@/layouts/TocLayout.vue";
import { useLearnerSession } from "@/composables/useLearnerSession";
import { getDashboard, mentorSession, submitEvaluation, tutorSession } from "@/services/productFlowApi";

const { learnerId } = useLearnerSession();

const tutorForm = reactive({
  subject: "math",
  message: "今天我该优先做什么训练？",
});

const mentorForm = reactive({
  topic: "AI 教育个性化学习效果评估",
  stage: "method",
});

const evalForm = reactive({
  math: 82,
  english: 78,
  research: 74,
});

const tutorResult = ref<{ reply: string; next_action: string } | null>(null);
const mentorResult = ref<{ guidance: string; deliverable: string } | null>(null);
const evalResult = ref<Record<string, unknown> | null>(null);
const dashboardResult = ref<Record<string, unknown> | null>(null);
const busy = ref(false);

function ensureLearner() {
  if (!learnerId.value) {
    ElMessage.warning("请先在流程驾驶舱创建学习者");
    return false;
  }
  return true;
}

async function runTutor() {
  if (!ensureLearner()) return;
  busy.value = true;
  try {
    tutorResult.value = await tutorSession({
      learner_id: learnerId.value,
      subject: tutorForm.subject,
      message: tutorForm.message,
    });
  } catch (err) {
    ElMessage.error((err as Error).message);
  } finally {
    busy.value = false;
  }
}

async function runMentor() {
  if (!ensureLearner()) return;
  busy.value = true;
  try {
    mentorResult.value = await mentorSession({
      learner_id: learnerId.value,
      topic: mentorForm.topic,
      stage: mentorForm.stage,
    });
  } catch (err) {
    ElMessage.error((err as Error).message);
  } finally {
    busy.value = false;
  }
}

async function runEvaluation() {
  if (!ensureLearner()) return;
  busy.value = true;
  try {
    evalResult.value = await submitEvaluation({
      learner_id: learnerId.value,
      scores: [
        { subject: "math", score: Number(evalForm.math) },
        { subject: "english", score: Number(evalForm.english) },
        { subject: "research", score: Number(evalForm.research) },
      ],
    });
    ElMessage.success("评估提交成功");
  } catch (err) {
    ElMessage.error((err as Error).message);
  } finally {
    busy.value = false;
  }
}

async function loadDashboard() {
  if (!ensureLearner()) return;
  busy.value = true;
  try {
    dashboardResult.value = await getDashboard(learnerId.value);
  } catch (err) {
    ElMessage.error((err as Error).message);
  } finally {
    busy.value = false;
  }
}
</script>

<template>
  <TocLayout>
    <section class="toc-card page-head">
      <h1 class="toc-title">学习中心</h1>
      <p class="toc-subtitle">学科导师、科研导师、评估提交与仪表盘查询统一在一个用户页面内。</p>
      <el-tag type="success">当前学习者：{{ learnerId || "未绑定" }}</el-tag>
    </section>

    <section class="toc-grid cols-2 panels">
      <el-card shadow="never" class="toc-card">
        <template #header>学科导师</template>
        <el-form label-position="top">
          <el-form-item label="学科">
            <el-select v-model="tutorForm.subject">
              <el-option label="math" value="math" />
              <el-option label="english" value="english" />
            </el-select>
          </el-form-item>
          <el-form-item label="问题">
            <el-input v-model="tutorForm.message" />
          </el-form-item>
          <el-button type="primary" :loading="busy" @click="runTutor">获取导师建议</el-button>
        </el-form>
        <el-divider />
        <pre>{{ JSON.stringify(tutorResult, null, 2) }}</pre>
      </el-card>

      <el-card shadow="never" class="toc-card">
        <template #header>科研导师</template>
        <el-form label-position="top">
          <el-form-item label="主题">
            <el-input v-model="mentorForm.topic" />
          </el-form-item>
          <el-form-item label="阶段">
            <el-select v-model="mentorForm.stage">
              <el-option label="problem" value="problem" />
              <el-option label="literature" value="literature" />
              <el-option label="method" value="method" />
              <el-option label="writing" value="writing" />
            </el-select>
          </el-form-item>
          <el-button type="primary" :loading="busy" @click="runMentor">获取科研建议</el-button>
        </el-form>
        <el-divider />
        <pre>{{ JSON.stringify(mentorResult, null, 2) }}</pre>
      </el-card>

      <el-card shadow="never" class="toc-card">
        <template #header>评估提交</template>
        <el-form label-position="top" class="scores">
          <el-form-item label="数学">
            <el-input-number v-model="evalForm.math" :min="0" :max="100" />
          </el-form-item>
          <el-form-item label="英语">
            <el-input-number v-model="evalForm.english" :min="0" :max="100" />
          </el-form-item>
          <el-form-item label="科研">
            <el-input-number v-model="evalForm.research" :min="0" :max="100" />
          </el-form-item>
        </el-form>
        <el-button type="warning" :loading="busy" @click="runEvaluation">提交评估</el-button>
        <el-divider />
        <pre>{{ JSON.stringify(evalResult, null, 2) }}</pre>
      </el-card>

      <el-card shadow="never" class="toc-card">
        <template #header>仪表盘</template>
        <el-button type="success" plain :loading="busy" @click="loadDashboard">刷新学习仪表盘</el-button>
        <el-divider />
        <pre>{{ JSON.stringify(dashboardResult, null, 2) }}</pre>
      </el-card>
    </section>
  </TocLayout>
</template>

<style scoped>
.page-head {
  padding: 16px;
}

.panels {
  margin-top: 14px;
}

.scores {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
}

pre {
  margin: 0;
  max-height: 260px;
  overflow: auto;
  font-size: 12px;
}

@media (max-width: 980px) {
  .scores {
    grid-template-columns: 1fr;
  }
}
</style>
