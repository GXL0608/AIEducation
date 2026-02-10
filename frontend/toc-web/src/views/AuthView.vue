<script setup lang="ts">
import { reactive, ref } from "vue";
import { ElMessage } from "element-plus";
import { useRouter } from "vue-router";
import TocLayout from "@/layouts/TocLayout.vue";
import { loginAccount, registerAccount } from "@/services/accountApi";
import { useAuthSession } from "@/composables/useAuthSession";
import { useLearnerSession } from "@/composables/useLearnerSession";

const router = useRouter();
const { setSession, isLoggedIn, userId, clearSession } = useAuthSession();
const { setLearnerId } = useLearnerSession();
const loading = ref(false);
const active = ref("login");

const loginForm = reactive({
  email: "toc@example.com",
  password: "secret123",
});

const registerForm = reactive({
  name: "ToC User",
  email: "toc@example.com",
  password: "secret123",
  target: "高考提分 + 科研能力提升",
  weekly_hours: 12,
});

async function handleLogin() {
  loading.value = true;
  try {
    const res = await loginAccount(loginForm);
    setSession(res.user.user_id, res.session.token);
    setLearnerId(res.user.learner_id);
    ElMessage.success("登录成功");
    router.push("/flow");
  } catch (err) {
    ElMessage.error((err as Error).message);
  } finally {
    loading.value = false;
  }
}

async function handleRegister() {
  loading.value = true;
  try {
    const res = await registerAccount(registerForm);
    setSession(res.user.user_id, res.session.token);
    setLearnerId(res.user.learner_id);
    ElMessage.success("注册成功，已自动登录");
    router.push("/flow");
  } catch (err) {
    ElMessage.error((err as Error).message);
  } finally {
    loading.value = false;
  }
}

function logout() {
  clearSession();
  setLearnerId("");
  ElMessage.success("已退出登录");
}
</script>

<template>
  <TocLayout>
    <section class="toc-card auth-card">
      <h1 class="toc-title">账号中心</h1>
      <p class="toc-subtitle">ToC 产品需要账号、会话和长期学习档案。这里是正式入口。</p>

      <el-alert
        v-if="isLoggedIn"
        type="success"
        :closable="false"
        show-icon
        :title="`当前已登录用户：${userId}`"
        class="mb"
      />

      <el-tabs v-model="active" type="border-card">
        <el-tab-pane label="登录" name="login">
          <el-form label-position="top">
            <el-form-item label="邮箱">
              <el-input v-model="loginForm.email" />
            </el-form-item>
            <el-form-item label="密码">
              <el-input v-model="loginForm.password" type="password" show-password />
            </el-form-item>
            <div class="buttons">
              <el-button type="primary" :loading="loading" @click="handleLogin">登录</el-button>
              <el-button v-if="isLoggedIn" @click="logout">退出</el-button>
            </div>
          </el-form>
        </el-tab-pane>

        <el-tab-pane label="注册" name="register">
          <el-form label-position="top">
            <el-form-item label="姓名">
              <el-input v-model="registerForm.name" />
            </el-form-item>
            <el-form-item label="邮箱">
              <el-input v-model="registerForm.email" />
            </el-form-item>
            <el-form-item label="密码">
              <el-input v-model="registerForm.password" type="password" show-password />
            </el-form-item>
            <el-form-item label="学习目标">
              <el-input v-model="registerForm.target" />
            </el-form-item>
            <el-form-item label="每周学习小时">
              <el-input-number v-model="registerForm.weekly_hours" :min="1" :max="80" />
            </el-form-item>
            <el-button type="primary" :loading="loading" @click="handleRegister">注册并开始学习</el-button>
          </el-form>
        </el-tab-pane>
      </el-tabs>
    </section>
  </TocLayout>
</template>

<style scoped>
.auth-card {
  padding: 16px;
}

.mb {
  margin-bottom: 12px;
}

.buttons {
  display: flex;
  gap: 10px;
}
</style>
