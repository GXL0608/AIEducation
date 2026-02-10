# 运营执行手册（Run -> Backlog -> Daily）

## 1. 目标

把“多代理规划能力”转换成“日常可执行生产流”。

## 2. 标准流程

0. 一键启动主产品流程（推荐）
   - 目标：初始化学习者、学习计划、Backlog、Daily Plan
   - 接口：`POST /api/v1/product-flow/start`
1. 执行 Team Build Run
   - 目标：形成阶段产物并走审查轮次
   - 接口：`POST /api/v1/system/build-run`
2. 生成 Sprint Backlog
   - 目标：将阶段任务拆为可执行条目
   - 接口：`POST /api/v1/system/backlog/generate`
3. 生成 Daily Plan
   - 目标：按优先级和 Sprint 约束选出当天任务
   - 接口：`POST /api/v1/system/daily-plan/create`
4. 任务状态推进
   - 目标：把 `todo` 逐步推进为 `doing/done`
   - 接口：`POST /api/v1/system/backlog/item-status`
5. 审查复盘
   - 目标：确认是否满足发布门禁
   - 接口：`POST /api/v1/review/gate-check`
6. 推进主流程下一步
   - 目标：按阶段自动执行 tutor/mentor/evaluation/dashboard
   - 接口：`POST /api/v1/product-flow/advance`
7. 自动推进到完成
   - 目标：快速跑完主流程，直接拿到完整复盘态
   - 接口：`POST /api/v1/product-flow/advance-auto`

## 3. 建议节奏

- 每周一：生成或刷新 Sprint Backlog
- 每天早上：生成 Daily Plan
- 每天收工前：更新任务状态 + 审查复盘

## 4. 自动化脚本

- 运营包导出：
  - `python3 scripts/generate_operational_pack.py --sprints 3`
- 每日循环：
  - `python3 scripts/run_daily_execution_cycle.py --max-items 5`
