# ToC 前端架构（Vue3 + Element Plus）

## 1. 目录结构

- `frontend/toc-web/src/router`：路由定义
- `frontend/toc-web/src/layouts`：统一导航壳层
- `frontend/toc-web/src/views`：页面级视图
- `frontend/toc-web/src/services`：API 请求层
- `frontend/toc-web/src/composables`：会话与流程状态复用逻辑
- `frontend/toc-web/src/types`：类型定义
- `frontend/toc-web/src/styles`：主题与视觉变量

## 2. 页面职责

1. `/welcome`
   - 产品定位、价值主张、入口引导
2. `/flow`
   - 主流程初始化、逐步推进、自动推进、风险与建议、事件时间线
3. `/learning`
   - 学科导师、科研导师、评估提交、仪表盘查询

## 3. API 对接

- 主流程：
  - `POST /api/v1/product-flow/start`
  - `POST /api/v1/product-flow/advance`
  - `POST /api/v1/product-flow/advance-auto`
  - `GET /api/v1/product-flow/{learner_id}`
  - `GET /api/v1/product-flow/{learner_id}/overview`
  - `GET /api/v1/product-flow/{learner_id}/events`
- 学习中心：
  - `POST /api/v1/tutor/session`
  - `POST /api/v1/research/mentor`
  - `POST /api/v1/evaluation/submit`
  - `GET /api/v1/dashboard/{learner_id}`

## 4. 状态策略

- 学习者 ID 通过 `localStorage` 持久化，跨页面共享
- 流程页将 `flow/overview/events` 合并刷新，避免局部状态漂移
- API 错误统一在前端消息层处理
