<script setup lang="ts">
import { onMounted, ref } from "vue";
import { ElMessage } from "element-plus";
import TocLayout from "@/layouts/TocLayout.vue";
import { getLearningRecords } from "@/services/accountApi";
import { useLearnerSession } from "@/composables/useLearnerSession";

const { learnerId } = useLearnerSession();
const loading = ref(false);
const records = ref<Record<string, unknown> | null>(null);

async function loadRecords() {
  if (!learnerId.value) {
    ElMessage.warning("请先在流程页或账号页绑定学习者");
    return;
  }
  loading.value = true;
  try {
    records.value = await getLearningRecords(learnerId.value);
  } catch (err) {
    ElMessage.error((err as Error).message);
  } finally {
    loading.value = false;
  }
}

onMounted(async () => {
  if (learnerId.value) await loadRecords();
});
</script>

<template>
  <TocLayout>
    <section class="toc-card page">
      <div class="head">
        <div>
          <h1 class="toc-title">学习记录</h1>
          <p class="toc-subtitle">查看计划、对话、评估和事件时间线，支持长期学习追踪。</p>
        </div>
        <el-button type="primary" :loading="loading" @click="loadRecords">刷新记录</el-button>
      </div>

      <el-empty v-if="!learnerId" description="未绑定学习者 ID" />
      <template v-else>
        <el-row :gutter="12">
          <el-col :xs="24" :md="6">
            <el-card shadow="never">
              <template #header>计划数</template>
              <p class="kpi">{{ (records?.summary as any)?.plans ?? "--" }}</p>
            </el-card>
          </el-col>
          <el-col :xs="24" :md="6">
            <el-card shadow="never">
              <template #header>学科会话</template>
              <p class="kpi">{{ (records?.summary as any)?.tutor_sessions ?? "--" }}</p>
            </el-card>
          </el-col>
          <el-col :xs="24" :md="6">
            <el-card shadow="never">
              <template #header>科研会话</template>
              <p class="kpi">{{ (records?.summary as any)?.mentor_sessions ?? "--" }}</p>
            </el-card>
          </el-col>
          <el-col :xs="24" :md="6">
            <el-card shadow="never">
              <template #header>评估次数</template>
              <p class="kpi">{{ (records?.summary as any)?.evaluations ?? "--" }}</p>
            </el-card>
          </el-col>
        </el-row>

        <el-divider />
        <h3>事件时间线</h3>
        <el-timeline>
          <el-timeline-item
            v-for="(evt, idx) in ((records?.events as any[]) || []).slice().reverse()"
            :key="idx"
            :timestamp="String(evt.created_at || '')"
          >
            <span class="event-pill">{{ String(evt.event || "event") }}</span>
            <div class="body">{{ JSON.stringify(evt) }}</div>
          </el-timeline-item>
        </el-timeline>
      </template>
    </section>
  </TocLayout>
</template>

<style scoped>
.page {
  padding: 16px;
}

.head {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 12px;
}

.kpi {
  margin: 0;
  font-size: 28px;
  font-weight: 800;
}

.body {
  margin-top: 6px;
  font-size: 12px;
  opacity: 0.8;
  word-break: break-all;
}

@media (max-width: 980px) {
  .head {
    flex-direction: column;
  }
}
</style>
