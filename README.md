# AI-Native Education System

一个完整可运行的 AI 教育系统原型，包含：

- 10 角色多代理团队定义与高压审查机制
- 学习计划引擎（应试 + 能力双轨）
- 数学/英语导师会话引擎
- 科研导师引擎
- 学习评估与仪表盘
- 发布审查门禁（打回/放行）
- 团队构建 Run（自动阶段执行 + 审查循环）
- Sprint Backlog 自动生成
- Daily Plan 执行编排与任务状态更新
- 主产品流程状态机（一键启动 + 逐步推进）
- ToC 前端重构（Vue3 + Element Plus + Router + API 服务层）
- 账号体系（注册/登录）、个人资料、学习记录、订阅中心（支付占位）
- 后端 HTTP API（无第三方依赖）
- 前端可交互页面
- 自动化文档生成与测试

## 项目结构

```text
aiedu/                  # 核心领域层（计划、导师、评估、审查、存储、引擎）
backend/api_server.py   # HTTP API + 静态页面服务
frontend/toc-web/       # ToC 正式前端（Vue3 + Element Plus）
frontend/app/           # 旧版 demo 页面（fallback）
config/                 # 代理团队配置与流程
docs/                   # PRD、架构、算法、路线图
orchestrator/           # 启动包与完整交付包生成器
tests/                  # 单元与集成测试
```

## ToC 前端开发（推荐）

```bash
cd frontend/toc-web
npm install
npm run dev
```

访问：`http://127.0.0.1:5173`

前端路由：
- `/#/welcome`
- `/#/auth`
- `/#/flow`
- `/#/learning`
- `/#/profile`
- `/#/records`
- `/#/subscription`

## ToC 前端生产构建

```bash
bash scripts/build_toc_web.sh
```

## 一键运行后端 + 静态前端

```bash
bash scripts/start_system.sh
```

`scripts/start_system.sh` 会优先加载 `frontend/toc-web/dist`；如果未构建，则回退到 `frontend/app`。

打开浏览器访问：`http://127.0.0.1:8080`

产品驾驶舱：`http://127.0.0.1:8080/product.html`

## 生成团队启动包

```bash
python3 orchestrator/main.py \
  --context docs/00_seed_prompt.cleaned.md \
  --agents config/agents.json \
  --workflow config/workflow.json \
  --output outputs
```

## 生成完整角色交付包

```bash
python3 orchestrator/full_build.py \
  --agents config/agents.json \
  --workflow config/workflow.json \
  --output outputs/full_pack
```

## 运行本地演示流

```bash
python3 scripts/demo_flow.py
```

## 主产品流程演示

```bash
python3 scripts/demo_main_flow.py
```

## 生成团队 Run + Backlog 运营包

```bash
python3 scripts/generate_operational_pack.py \
  --project "AI 原生教育系统" \
  --objective "团队协同交付" \
  --sprints 3 \
  --output outputs/operational_pack
```

## 执行每日任务循环

```bash
python3 scripts/run_daily_execution_cycle.py --max-items 5 --output outputs/daily_cycle_report.md
```

运营手册：`docs/08_operations_playbook.md`

## 运行测试

```bash
python3 -m unittest discover -s tests -p "test_*.py"
```
