<script setup lang="ts">
import { onMounted, reactive, ref } from "vue";
import { ElMessage } from "element-plus";
import TocLayout from "@/layouts/TocLayout.vue";
import {
  activateSubscription,
  createSubscriptionCheckout,
  getSubscriptionPlans,
} from "@/services/accountApi";
import { useAuthSession } from "@/composables/useAuthSession";

const { userId, isLoggedIn } = useAuthSession();
const loading = ref(false);
const plans = ref<Array<{ plan_code: string; name: string; monthly_price: number; features: string[] }>>([]);
const latestOrder = ref<Record<string, unknown> | null>(null);
const activeResult = ref<Record<string, unknown> | null>(null);

const form = reactive({
  plan_code: "PRO",
  billing_cycle: "monthly" as "monthly" | "yearly",
});

async function loadPlans() {
  loading.value = true;
  try {
    const res = await getSubscriptionPlans();
    plans.value = res.plans;
  } catch (err) {
    ElMessage.error((err as Error).message);
  } finally {
    loading.value = false;
  }
}

async function checkout() {
  if (!userId.value) {
    ElMessage.warning("请先登录账号");
    return;
  }
  loading.value = true;
  try {
    latestOrder.value = await createSubscriptionCheckout({
      user_id: userId.value,
      plan_code: form.plan_code,
      billing_cycle: form.billing_cycle,
    });
    ElMessage.success("下单成功（占位流程）");
  } catch (err) {
    ElMessage.error((err as Error).message);
  } finally {
    loading.value = false;
  }
}

async function activate() {
  if (!userId.value || !latestOrder.value) {
    ElMessage.warning("请先创建订单");
    return;
  }
  loading.value = true;
  try {
    activeResult.value = await activateSubscription({
      user_id: userId.value,
      order_id: String(latestOrder.value.order_id || ""),
    });
    ElMessage.success("订阅已激活");
  } catch (err) {
    ElMessage.error((err as Error).message);
  } finally {
    loading.value = false;
  }
}

onMounted(async () => {
  await loadPlans();
});
</script>

<template>
  <TocLayout>
    <section class="toc-card page">
      <h1 class="toc-title">订阅中心</h1>
      <p class="toc-subtitle">当前为支付占位流程，可展示套餐、下单、激活和账户计划升级。</p>
      <el-tag type="success">登录状态：{{ isLoggedIn ? "已登录" : "未登录" }}</el-tag>

      <el-row :gutter="12" class="plans">
        <el-col v-for="plan in plans" :key="plan.plan_code" :xs="24" :md="8">
          <el-card shadow="never">
            <template #header>{{ plan.name }} ({{ plan.plan_code }})</template>
            <p class="price">¥{{ plan.monthly_price }} / 月</p>
            <ul>
              <li v-for="item in plan.features" :key="item">{{ item }}</li>
            </ul>
          </el-card>
        </el-col>
      </el-row>

      <el-divider />
      <el-form label-position="top" class="form">
        <div class="grid">
          <el-form-item label="套餐">
            <el-select v-model="form.plan_code">
              <el-option v-for="plan in plans" :key="plan.plan_code" :label="plan.name" :value="plan.plan_code" />
            </el-select>
          </el-form-item>
          <el-form-item label="结算周期">
            <el-select v-model="form.billing_cycle">
              <el-option label="monthly" value="monthly" />
              <el-option label="yearly" value="yearly" />
            </el-select>
          </el-form-item>
        </div>
        <div class="buttons">
          <el-button type="primary" :loading="loading" @click="checkout">创建订单</el-button>
          <el-button type="success" plain :loading="loading" @click="activate">激活订阅</el-button>
        </div>
      </el-form>

      <el-divider />
      <h3>订单结果</h3>
      <pre>{{ JSON.stringify(latestOrder, null, 2) }}</pre>
      <h3>激活结果</h3>
      <pre>{{ JSON.stringify(activeResult, null, 2) }}</pre>
    </section>
  </TocLayout>
</template>

<style scoped>
.page {
  padding: 16px;
}

.plans {
  margin-top: 12px;
}

.price {
  margin: 0 0 8px;
  font-size: 24px;
  font-weight: 800;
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
  max-height: 220px;
  overflow: auto;
  font-size: 12px;
}

@media (max-width: 980px) {
  .grid {
    grid-template-columns: 1fr;
  }

  .buttons {
    flex-direction: column;
  }
}
</style>
