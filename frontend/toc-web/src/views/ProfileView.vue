<script setup lang="ts">
import { onMounted, reactive, ref } from "vue";
import { ElMessage } from "element-plus";
import TocLayout from "@/layouts/TocLayout.vue";
import { getAccountProfile, updateAccountProfile } from "@/services/accountApi";
import { useAuthSession } from "@/composables/useAuthSession";
import { useLearnerSession } from "@/composables/useLearnerSession";

const { userId, isLoggedIn } = useAuthSession();
const { setLearnerId } = useLearnerSession();
const loading = ref(false);
const profile = ref<Record<string, unknown> | null>(null);

const form = reactive({
  name: "",
  target: "",
  weekly_hours: 10,
});

async function loadProfile() {
  if (!userId.value) return;
  loading.value = true;
  try {
    const res = await getAccountProfile(userId.value);
    profile.value = res;
    const user = (res.user || {}) as Record<string, unknown>;
    const learner = (res.learner || {}) as Record<string, unknown>;
    form.name = String(user.name || "");
    form.target = String(learner.target || "");
    form.weekly_hours = Number(learner.weekly_hours || 10);
    if (user.learner_id) setLearnerId(String(user.learner_id));
  } catch (err) {
    ElMessage.error((err as Error).message);
  } finally {
    loading.value = false;
  }
}

async function saveProfile() {
  if (!userId.value) return;
  loading.value = true;
  try {
    const res = await updateAccountProfile({
      user_id: userId.value,
      name: form.name,
      target: form.target,
      weekly_hours: Number(form.weekly_hours),
    });
    profile.value = res;
    ElMessage.success("资料已更新");
  } catch (err) {
    ElMessage.error((err as Error).message);
  } finally {
    loading.value = false;
  }
}

onMounted(async () => {
  if (userId.value) await loadProfile();
});
</script>

<template>
  <TocLayout>
    <section class="toc-card profile-card">
      <h1 class="toc-title">个人资料</h1>
      <p class="toc-subtitle">管理用户信息与学习目标，让 AI 流程持续贴合你当前阶段。</p>

      <el-empty v-if="!isLoggedIn" description="请先登录" />

      <template v-else>
        <el-form label-position="top" class="form">
          <div class="grid">
            <el-form-item label="姓名">
              <el-input v-model="form.name" />
            </el-form-item>
            <el-form-item label="每周学习小时">
              <el-input-number v-model="form.weekly_hours" :min="1" :max="80" />
            </el-form-item>
          </div>
          <el-form-item label="学习目标">
            <el-input v-model="form.target" />
          </el-form-item>
          <div class="buttons">
            <el-button :loading="loading" @click="loadProfile">刷新</el-button>
            <el-button type="primary" :loading="loading" @click="saveProfile">保存资料</el-button>
          </div>
        </el-form>

        <el-divider />
        <h3>资料快照</h3>
        <pre>{{ JSON.stringify(profile, null, 2) }}</pre>
      </template>
    </section>
  </TocLayout>
</template>

<style scoped>
.profile-card {
  padding: 16px;
}

.grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}

.buttons {
  display: flex;
  gap: 10px;
}

pre {
  margin: 0;
  max-height: 320px;
  overflow: auto;
  font-size: 12px;
}

@media (max-width: 980px) {
  .grid {
    grid-template-columns: 1fr;
  }
}
</style>
