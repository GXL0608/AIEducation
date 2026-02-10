import { createRouter, createWebHashHistory } from "vue-router";

const routes = [
  {
    path: "/",
    redirect: "/welcome",
  },
  {
    path: "/welcome",
    name: "welcome",
    component: () => import("@/views/WelcomeView.vue"),
  },
  {
    path: "/flow",
    name: "flow",
    component: () => import("@/views/ProductFlowView.vue"),
  },
  {
    path: "/auth",
    name: "auth",
    component: () => import("@/views/AuthView.vue"),
  },
  {
    path: "/profile",
    name: "profile",
    component: () => import("@/views/ProfileView.vue"),
  },
  {
    path: "/learning",
    name: "learning",
    component: () => import("@/views/LearningCenterView.vue"),
  },
  {
    path: "/records",
    name: "records",
    component: () => import("@/views/RecordsView.vue"),
  },
  {
    path: "/subscription",
    name: "subscription",
    component: () => import("@/views/SubscriptionView.vue"),
  },
];

const router = createRouter({
  history: createWebHashHistory(),
  routes,
});

export default router;
