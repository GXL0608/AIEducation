# 完整系统使用手册（v0.2）

## 1. 系统定位

该系统用于在现实考试仍存在的过渡期，提供 AI 主导的学习闭环：

- 应试提分：数学、英语专项训练
- 能力构建：科研导师与项目训练
- 审查门禁：确保交付质量不过线不放行

## 2. 角色协作

1. 产品经理定义范围和里程碑
2. 系统策略师设计双轨路径
3. 架构总监设计技术边界
4. 算法工程师定义推荐和评估逻辑
5. 前后端工程实现产品链路
6. 测试工程建立质量护栏
7. 交付负责人验证上线体验
8. 竞品分析反哺策略
9. 高压审查员执行打回和放行

## 3. 核心链路

1. 创建学习者
2. 生成学习计划
3. 进入学科导师/科研导师训练
4. 提交评估结果
5. 查看学习仪表盘
6. 触发审查门禁判断是否放行

## 4. 原型接口

- `POST /api/v1/learners`
- `POST /api/v1/learning-plan/generate`
- `POST /api/v1/tutor/session`
- `POST /api/v1/research/mentor`
- `POST /api/v1/evaluation/submit`
- `GET /api/v1/dashboard/{learner_id}`
- `POST /api/v1/review/gate-check`
- `POST /api/v1/system/build-run`
- `GET /api/v1/system/build-run/{run_id}`
- `POST /api/v1/system/backlog/generate`
- `GET /api/v1/system/backlog/{backlog_id}`
- `POST /api/v1/system/backlog/item-status`
- `POST /api/v1/system/daily-plan/create`
- `GET /api/v1/system/daily-plan/{plan_id}`
- `POST /api/v1/product-flow/start`
- `POST /api/v1/product-flow/advance`
- `POST /api/v1/product-flow/advance-auto`
- `GET /api/v1/product-flow/{learner_id}`
- `GET /api/v1/product-flow/{learner_id}/overview`
- `GET /api/v1/product-flow/{learner_id}/events`

## 5. 启动方式

```bash
cd frontend/toc-web
npm install
npm run build
bash scripts/start_system.sh
```

浏览器访问：

`http://127.0.0.1:8080`
