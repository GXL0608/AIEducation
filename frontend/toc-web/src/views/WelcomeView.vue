<script setup lang="ts">
import { useRouter } from "vue-router";
import TocLayout from "@/layouts/TocLayout.vue";

const router = useRouter();

function goFlow() {
  router.push("/flow");
}
</script>

<template>
  <TocLayout>
    <section class="hero toc-card">
      <div>
        <p class="tag">ToC 正式版前端</p>
        <h1 class="toc-title">面向真实用户的 AI 教育产品</h1>
        <p class="toc-subtitle">
          以主流程驱动学习闭环：目标设定、计划拆解、每日执行、导师反馈、评估复盘。
        </p>
        <div class="cta">
          <el-button type="primary" size="large" @click="goFlow">进入流程驾驶舱</el-button>
          <el-button size="large" @click="router.push('/learning')">进入学习中心</el-button>
        </div>
      </div>
      <div class="stats">
        <div class="stat">
          <p class="label">产品形态</p>
          <p class="value">ToC</p>
        </div>
        <div class="stat">
          <p class="label">前端栈</p>
          <p class="value">Vue3 + Element Plus</p>
        </div>
        <div class="stat">
          <p class="label">核心模式</p>
          <p class="value">双轨学习</p>
        </div>
      </div>
    </section>

    <section class="toc-grid cols-3 cards">
      <article class="toc-card card">
        <h3>应试轨道</h3>
        <p>保持现实考试适配，围绕提分目标动态出题、诊断和修复薄弱环节。</p>
      </article>
      <article class="toc-card card">
        <h3>能力轨道</h3>
        <p>将项目实践和科研训练纳入学习日常，不只追求分数，还追求可迁移能力。</p>
      </article>
      <article class="toc-card card">
        <h3>运营闭环</h3>
        <p>流程阶段有状态、事件有时间线、风险有提示、下一步有可执行建议。</p>
      </article>
    </section>
  </TocLayout>
</template>

<style scoped>
.hero {
  display: grid;
  grid-template-columns: 1.4fr 1fr;
  gap: 20px;
  padding: 20px;
}

.tag {
  margin: 0 0 10px;
  display: inline-flex;
  padding: 4px 10px;
  border-radius: 999px;
  background: #ebfff9;
  color: #0a6f5d;
  font-weight: 700;
  font-size: 12px;
}

.cta {
  margin-top: 14px;
  display: flex;
  gap: 10px;
}

.stats {
  display: grid;
  gap: 10px;
}

.stat {
  border: 1px solid var(--toc-line);
  border-radius: 12px;
  padding: 10px;
  background: #fff9ef;
}

.label {
  margin: 0;
  opacity: 0.76;
  font-size: 12px;
}

.value {
  margin: 6px 0 0;
  font-weight: 800;
}

.cards {
  margin-top: 14px;
}

.card {
  padding: 14px;
}

.card h3 {
  margin-top: 0;
}

@media (max-width: 980px) {
  .hero {
    grid-template-columns: 1fr;
  }

  .cta {
    flex-direction: column;
  }
}
</style>
