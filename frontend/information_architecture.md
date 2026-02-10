# 前端信息架构（MVP）

## 页面结构

1. `/` 首页
   - 产品价值说明
   - 目标输入入口（考试目标/项目目标）
2. `/workspace`
   - 今日任务清单
   - 学习时钟与进度
   - 快捷进入 AI 教师对话
3. `/tutor/math`
   - 数学老师会话
   - 题目拆解与步骤反馈
4. `/tutor/english`
   - 英语老师会话
   - 阅读/写作纠错与建议
5. `/mentor/research`
   - 科研导师会话
   - 选题与研究路径面板
6. `/dashboard`
   - 分数趋势
   - 能力雷达
   - 任务完成率
7. `/review`
   - 审查状态
   - 风险与打回记录

## 关键组件

- `GoalInputCard`
- `DailyTaskBoard`
- `TutorChatPanel`
- `LearningProgressChart`
- `MasteryRadar`
- `ReviewGateStatus`
