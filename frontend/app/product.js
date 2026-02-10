async function api(path, method = "GET", payload = null) {
  const options = { method, headers: { "Content-Type": "application/json" } };
  if (payload) options.body = JSON.stringify(payload);
  const res = await fetch(path, options);
  return res.json();
}

function setRaw(obj) {
  document.getElementById("raw").textContent = JSON.stringify(obj, null, 2);
}

function setLearnerId(id) {
  document.getElementById("learnerId").value = id;
}

function renderKpis(overview) {
  const holder = document.getElementById("kpis");
  const data = [
    { label: "流程完成率", value: `${Math.round((overview.progress.rate || 0) * 100)}%` },
    { label: "下一阶段", value: overview.next_stage || "completed" },
    { label: "Backlog 完成率", value: `${Math.round((overview.backlog_progress.completion_rate || 0) * 100)}%` },
    { label: "学习趋势分", value: `${overview.dashboard.score_trend_index}` },
  ];
  holder.innerHTML = data
    .map(
      (item) =>
        `<div class="kpi"><div class="label">${item.label}</div><div class="value">${item.value}</div></div>`,
    )
    .join("");
}

function renderStages(flow) {
  const node = document.getElementById("stages");
  node.innerHTML = (flow.stages || [])
    .map(
      (row) =>
        `<div class="stage ${row.status}"><span>${row.title}</span><strong>${row.status}</strong></div>`,
    )
    .join("");
  const rate = flow.progress?.rate || 0;
  document.getElementById("progressBar").style.width = `${Math.round(rate * 100)}%`;
  document.getElementById("progressLabel").textContent = `已完成 ${flow.progress.completed}/${flow.progress.total}`;
}

function renderRisksAndRecommendations(overview) {
  const risks = document.getElementById("risks");
  const recs = document.getElementById("recommendations");
  const riskRows = overview.risk_flags?.length ? overview.risk_flags : ["当前无显著风险。"];
  const recRows = overview.recommendations?.length ? overview.recommendations : ["继续按计划推进。"];
  risks.innerHTML = riskRows.map((row) => `<li>${row}</li>`).join("");
  recs.innerHTML = recRows.map((row) => `<li>${row}</li>`).join("");
}

function renderTimeline(payload) {
  const node = document.getElementById("timeline");
  const rows = payload.events || [];
  node.innerHTML = rows
    .slice()
    .reverse()
    .map(
      (row) =>
        `<div class="event"><div><strong>${row.event}</strong></div><div>${row.created_at || ""}</div></div>`,
    )
    .join("");
}

async function refreshAll() {
  const learnerId = document.getElementById("learnerId").value.trim();
  if (!learnerId) return;
  const [flow, overview, events] = await Promise.all([
    api(`/api/v1/product-flow/${learnerId}`),
    api(`/api/v1/product-flow/${learnerId}/overview`),
    api(`/api/v1/product-flow/${learnerId}/events`),
  ]);
  renderStages(flow);
  renderKpis(overview);
  renderRisksAndRecommendations(overview);
  renderTimeline(events);
  setRaw({ flow, overview, events });
}

document.getElementById("startBtn").addEventListener("click", async () => {
  const payload = {
    name: document.getElementById("name").value,
    target: document.getElementById("target").value,
    weekly_hours: Number(document.getElementById("weeklyHours").value),
    project_name: document.getElementById("projectName").value,
    sprint_count: Number(document.getElementById("sprintCount").value),
    max_daily_items: Number(document.getElementById("dailyMaxItems").value),
    exam_track: true,
    project_track: true,
  };
  const data = await api("/api/v1/product-flow/start", "POST", payload);
  const learnerId = data?.learner?.learner_id;
  if (learnerId) setLearnerId(learnerId);
  setRaw(data);
  await refreshAll();
});

document.getElementById("nextBtn").addEventListener("click", async () => {
  const learnerId = document.getElementById("learnerId").value.trim();
  if (!learnerId) return;
  const payload = {
    learner_id: learnerId,
    subject: document.getElementById("subject").value,
    message: document.getElementById("message").value,
    topic: document.getElementById("topic").value,
    research_stage: document.getElementById("researchStage").value,
    scores: [
      { subject: "math", score: Number(document.getElementById("scoreMath").value) },
      { subject: "english", score: Number(document.getElementById("scoreEnglish").value) },
      { subject: "research", score: Number(document.getElementById("scoreResearch").value) },
    ],
  };
  const data = await api("/api/v1/product-flow/advance", "POST", payload);
  setRaw(data);
  await refreshAll();
});

document.getElementById("autoBtn").addEventListener("click", async () => {
  const learnerId = document.getElementById("learnerId").value.trim();
  if (!learnerId) return;
  const data = await api("/api/v1/product-flow/advance-auto", "POST", { learner_id: learnerId });
  setRaw(data);
  await refreshAll();
});

document.getElementById("refreshBtn").addEventListener("click", async () => {
  await refreshAll();
});
