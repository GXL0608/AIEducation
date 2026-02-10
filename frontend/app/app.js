async function api(path, method = "GET", payload = null) {
  const options = { method, headers: { "Content-Type": "application/json" } };
  if (payload) options.body = JSON.stringify(payload);
  const res = await fetch(path, options);
  return res.json();
}

function print(id, obj) {
  document.getElementById(id).textContent = JSON.stringify(obj, null, 2);
}

function fillLearnerIds(learnerId) {
  const ids = [
    "learnerIdPlan",
    "learnerIdTutor",
    "learnerIdMentor",
    "learnerIdEval",
    "learnerIdDashboard",
  ];
  ids.forEach((id) => {
    const el = document.getElementById(id);
    if (!el.value) el.value = learnerId;
  });
}

function fillRunId(runId) {
  const input = document.getElementById("runIdQuery");
  if (!input.value) input.value = runId;
}

function fillBacklogId(backlogId) {
  const input = document.getElementById("backlogIdQuery");
  if (!input.value) input.value = backlogId;
  const daily = document.getElementById("dailyBacklogId");
  if (!daily.value) daily.value = backlogId;
  const status = document.getElementById("statusBacklogId");
  if (!status.value) status.value = backlogId;
}

function fillDailyPlanId(planId) {
  const input = document.getElementById("dailyPlanIdQuery");
  if (!input.value) input.value = planId;
}

function fillFlowLearnerId(learnerId) {
  const input = document.getElementById("flowLearnerId");
  if (!input.value) input.value = learnerId;
}

document.getElementById("flowStartBtn").addEventListener("click", async () => {
  const payload = {
    name: document.getElementById("flowName").value,
    target: document.getElementById("flowTarget").value,
    weekly_hours: Number(document.getElementById("flowWeeklyHours").value),
    project_name: document.getElementById("flowProjectName").value,
    sprint_count: Number(document.getElementById("flowSprintCount").value),
    max_daily_items: Number(document.getElementById("flowDailyMaxItems").value),
    exam_track: true,
    project_track: true,
  };
  const data = await api("/api/v1/product-flow/start", "POST", payload);
  print("flowResult", data);

  const learnerId = data?.learner?.learner_id;
  if (learnerId) {
    fillFlowLearnerId(learnerId);
    fillLearnerIds(learnerId);
  }
  const backlogId = data?.backlog?.backlog_id;
  if (backlogId) fillBacklogId(backlogId);
  const dailyPlanId = data?.daily_plan?.plan_id;
  if (dailyPlanId) fillDailyPlanId(dailyPlanId);
  if (Array.isArray(data?.backlog?.items) && data.backlog.items.length > 0) {
    document.getElementById("statusItemId").value = data.backlog.items[0].item_id;
  }
});

document.getElementById("flowGetBtn").addEventListener("click", async () => {
  const learnerId = document.getElementById("flowLearnerId").value;
  const data = await api(`/api/v1/product-flow/${learnerId}`);
  print("flowResult", data);
});

document.getElementById("flowAdvanceBtn").addEventListener("click", async () => {
  const payload = {
    learner_id: document.getElementById("flowLearnerId").value,
    subject: document.getElementById("flowSubject").value,
    message: document.getElementById("flowMessage").value,
    topic: document.getElementById("flowTopic").value,
    research_stage: document.getElementById("flowResearchStage").value,
    scores: [
      { subject: "math", score: Number(document.getElementById("flowScoreMath").value) },
      { subject: "english", score: Number(document.getElementById("flowScoreEnglish").value) },
      { subject: "research", score: Number(document.getElementById("flowScoreResearch").value) },
    ],
  };
  const data = await api("/api/v1/product-flow/advance", "POST", payload);
  print("flowResult", data);

  const learnerId = data?.flow?.learner_id;
  if (learnerId) {
    fillFlowLearnerId(learnerId);
    fillLearnerIds(learnerId);
  }
});

document.getElementById("createLearnerBtn").addEventListener("click", async () => {
  const payload = {
    name: document.getElementById("name").value,
    target: document.getElementById("target").value,
    weekly_hours: Number(document.getElementById("weekly_hours").value),
    exam_track: true,
    project_track: true,
  };
  const data = await api("/api/v1/learners", "POST", payload);
  print("learnerResult", data);
  if (data.learner_id) fillLearnerIds(data.learner_id);
});

document.getElementById("planBtn").addEventListener("click", async () => {
  const payload = { learner_id: document.getElementById("learnerIdPlan").value };
  const data = await api("/api/v1/learning-plan/generate", "POST", payload);
  print("planResult", data);
});

document.getElementById("tutorBtn").addEventListener("click", async () => {
  const payload = {
    learner_id: document.getElementById("learnerIdTutor").value,
    subject: document.getElementById("subject").value,
    message: document.getElementById("tutorMessage").value,
  };
  const data = await api("/api/v1/tutor/session", "POST", payload);
  print("tutorResult", data);
});

document.getElementById("mentorBtn").addEventListener("click", async () => {
  const payload = {
    learner_id: document.getElementById("learnerIdMentor").value,
    topic: document.getElementById("topic").value,
    stage: document.getElementById("stage").value,
  };
  const data = await api("/api/v1/research/mentor", "POST", payload);
  print("mentorResult", data);
});

document.getElementById("evalBtn").addEventListener("click", async () => {
  const payload = {
    learner_id: document.getElementById("learnerIdEval").value,
    scores: [
      { subject: "math", score: Number(document.getElementById("scoreMath").value) },
      { subject: "english", score: Number(document.getElementById("scoreEnglish").value) },
    ],
  };
  const data = await api("/api/v1/evaluation/submit", "POST", payload);
  print("evalResult", data);
});

document.getElementById("dashboardBtn").addEventListener("click", async () => {
  const learnerId = document.getElementById("learnerIdDashboard").value;
  const data = await api(`/api/v1/dashboard/${learnerId}`);
  print("dashboardResult", data);
});

document.getElementById("reviewBtn").addEventListener("click", async () => {
  const payload = {
    release_id: document.getElementById("releaseId").value,
    checks: [
      { name: "tests_passed", status: document.getElementById("checkTests").checked },
      { name: "p0_closed", status: document.getElementById("checkP0").checked },
      { name: "rollback_ready", status: document.getElementById("checkRollback").checked },
      { name: "observability_ready", status: document.getElementById("checkObs").checked },
    ],
  };
  const data = await api("/api/v1/review/gate-check", "POST", payload);
  print("reviewResult", data);
});

document.getElementById("runBuildBtn").addEventListener("click", async () => {
  const forceReject = document.getElementById("runForceReject").checked;
  const checks = forceReject
    ? {
        tests_passed: true,
        p0_closed: false,
        rollback_ready: false,
        observability_ready: true,
      }
    : {
        tests_passed: true,
        p0_closed: true,
        rollback_ready: true,
        observability_ready: true,
      };

  const payload = {
    project_name: document.getElementById("runProjectName").value,
    objective: document.getElementById("runObjective").value,
    checks,
    max_rounds: Number(document.getElementById("runRounds").value),
  };
  const data = await api("/api/v1/system/build-run", "POST", payload);
  print("runResult", data);
  if (data.run_id) fillRunId(data.run_id);
});

document.getElementById("runGetBtn").addEventListener("click", async () => {
  const runId = document.getElementById("runIdQuery").value;
  const data = await api(`/api/v1/system/build-run/${runId}`);
  print("runResult", data);
});

document.getElementById("backlogCreateBtn").addEventListener("click", async () => {
  const payload = {
    project_name: document.getElementById("backlogProjectName").value,
    sprint_count: Number(document.getElementById("backlogSprintCount").value),
  };
  const data = await api("/api/v1/system/backlog/generate", "POST", payload);
  print("backlogResult", data);
  if (data.backlog_id) fillBacklogId(data.backlog_id);
  if (Array.isArray(data.items) && data.items.length > 0 && !document.getElementById("statusItemId").value) {
    document.getElementById("statusItemId").value = data.items[0].item_id;
  }
});

document.getElementById("backlogGetBtn").addEventListener("click", async () => {
  const backlogId = document.getElementById("backlogIdQuery").value;
  const data = await api(`/api/v1/system/backlog/${backlogId}`);
  print("backlogResult", data);
});

document.getElementById("dailyCreateBtn").addEventListener("click", async () => {
  const payload = {
    backlog_id: document.getElementById("dailyBacklogId").value,
    day: document.getElementById("dailyDate").value || null,
    max_items: Number(document.getElementById("dailyMaxItems").value),
  };
  const data = await api("/api/v1/system/daily-plan/create", "POST", payload);
  print("dailyResult", data);
  if (data.plan_id) fillDailyPlanId(data.plan_id);
  if (Array.isArray(data.items) && data.items.length > 0 && !document.getElementById("statusItemId").value) {
    document.getElementById("statusItemId").value = data.items[0].item_id;
  }
});

document.getElementById("dailyGetBtn").addEventListener("click", async () => {
  const planId = document.getElementById("dailyPlanIdQuery").value;
  const data = await api(`/api/v1/system/daily-plan/${planId}`);
  print("dailyResult", data);
});

document.getElementById("statusUpdateBtn").addEventListener("click", async () => {
  const payload = {
    backlog_id: document.getElementById("statusBacklogId").value,
    item_id: document.getElementById("statusItemId").value,
    status: document.getElementById("statusValue").value,
  };
  const data = await api("/api/v1/system/backlog/item-status", "POST", payload);
  print("statusResult", data);
});
