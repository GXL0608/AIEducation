<script setup lang="ts">
import { computed } from "vue";
import { useRoute, useRouter } from "vue-router";
import { CreditCard, DataAnalysis, Grid, House, Reading, User, UserFilled } from "@element-plus/icons-vue";

const route = useRoute();
const router = useRouter();

const menu = [
  { index: "/welcome", label: "产品首页", icon: House },
  { index: "/auth", label: "登录注册", icon: UserFilled },
  { index: "/flow", label: "流程驾驶舱", icon: Grid },
  { index: "/learning", label: "学习中心", icon: Reading },
  { index: "/profile", label: "个人资料", icon: User },
  { index: "/records", label: "学习记录", icon: DataAnalysis },
  { index: "/subscription", label: "订阅中心", icon: CreditCard },
];

const active = computed(() => route.path);

function go(path: string) {
  router.push(path);
}
</script>

<template>
  <div class="toc-shell">
    <header class="topbar">
      <div class="brand">
        <div class="brand-badge">AI</div>
        <div>
          <p class="brand-title">AIEdu ToC</p>
          <p class="brand-subtitle">AI 双轨学习系统</p>
        </div>
      </div>
      <el-menu class="menu" mode="horizontal" :default-active="active" @select="go">
        <el-menu-item v-for="item in menu" :key="item.index" :index="item.index">
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.label }}</span>
        </el-menu-item>
      </el-menu>
    </header>

    <main class="toc-page">
      <slot />
    </main>
  </div>
</template>

<style scoped>
.topbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  border-bottom: 1px solid var(--toc-line);
  background: linear-gradient(90deg, #fff8e8, #f4fff9);
}

.brand {
  display: flex;
  align-items: center;
  gap: 10px;
}

.brand-badge {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  display: grid;
  place-items: center;
  font-weight: 800;
  color: white;
  background: linear-gradient(135deg, #0d8f6a, #075b52);
}

.brand-title {
  margin: 0;
  font-weight: 800;
}

.brand-subtitle {
  margin: 0;
  font-size: 12px;
  opacity: 0.76;
}

.menu {
  border-bottom: none;
  background: transparent;
}

@media (max-width: 980px) {
  .topbar {
    display: block;
  }

  .menu {
    margin-top: 8px;
  }
}
</style>
