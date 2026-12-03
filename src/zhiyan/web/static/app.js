const state = {
  user: null,
  plans: [],
  plan: null,
  pendingTaskId: null,
  recommendations: [],
  analytics: null,
  knowledge: null,
  taskContext: null,
  pendingCreateKey: null,
  confirmResolve: null,
};

const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];
const loading = $("#loadingOverlay");
const toast = $("#toast");
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
let toastTimer;

function setTheme(theme, persist = true) {
  const normalized = theme === "light" ? "light" : "dark";
  document.documentElement.dataset.theme = normalized;
  document.querySelector('meta[name="theme-color"]')?.setAttribute(
    "content",
    normalized === "light" ? "#f4f1fb" : "#08090d",
  );
  $("#themeIcon").setAttribute("href", normalized === "light" ? "#icon-sun" : "#icon-moon");
  $("#themeToggle").setAttribute("aria-label", normalized === "light" ? "切换到深色主题" : "切换到浅色主题");
  $("#themeToggle").setAttribute("aria-pressed", String(normalized === "light"));
  if (persist) localStorage.setItem("zhiyan-theme", normalized);
}

setTheme(localStorage.getItem("zhiyan-theme") || "dark", false);

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function setLoading(active, showOverlay = active) {
  loading.hidden = !showOverlay;
  $("#topProgress").classList.toggle("active", active);
  document.body.setAttribute("aria-busy", String(active));
}

function showToast(message, isError = false) {
  clearTimeout(toastTimer);
  toast.textContent = message;
  toast.className = isError ? "toast error" : "toast";
  toast.hidden = false;
  toastTimer = setTimeout(() => { toast.hidden = true; }, 3600);
}

async function api(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (options.body && !(options.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
  }
  let response;
  try {
    response = await fetch(path, { credentials: "same-origin", ...options, headers });
  } catch {
    throw new Error("网络连接失败，请检查连接后重试");
  }
  if (response.status === 204) return null;
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const message = data?.error?.message || "请求失败，请稍后重试";
    const error = new Error(message);
    error.status = response.status;
    throw error;
  }
  return data;
}

function showAuth() {
  document.body.classList.remove("authenticated", "sidebar-open", "sidebar-collapsed");
  state.user = null;
  state.plans = [];
  state.plan = null;
  revealView("authView");
  $("#dashboardView").hidden = true;
  $("#createView").hidden = true;
  $("#planView").hidden = true;
  $("#plansView").hidden = true;
  $("#assessmentsView").hidden = true;
  $("#analyticsView").hidden = true;
  $("#knowledgeView").hidden = true;
  $("#accountView").hidden = true;
  $("#mainNav").hidden = true;
  $("#accountMenu").hidden = true;
}

function showAuthenticated() {
  document.body.classList.add("authenticated");
  document.body.classList.remove("sidebar-open");
  $("#authView").hidden = true;
  $("#mainNav").hidden = false;
  $("#accountMenu").hidden = false;
  $("#navUserName").textContent = state.user.display_name;
  $("#navUserEmail").textContent = state.user.email;
  $("#navUserAvatar").textContent = state.user.display_name.trim().slice(0, 1) || "知";
  $("#sidebarToggle").setAttribute(
    "aria-expanded",
    String(!window.matchMedia("(max-width: 900px)").matches),
  );
}

function hideViews() {
  [
    "dashboardView",
    "createView",
    "planView",
    "plansView",
    "assessmentsView",
    "analyticsView",
    "knowledgeView",
    "accountView",
  ].forEach((id) => {
    $(`#${id}`).hidden = true;
  });
}

function revealView(id) {
  const view = $(`#${id}`);
  view.hidden = false;
  view.classList.remove("view-enter");
  void view.offsetWidth;
  view.classList.add("view-enter");
  if (!reducedMotion.matches) {
    window.scrollTo({ top: 0, behavior: "smooth" });
  } else {
    window.scrollTo(0, 0);
  }
}

function setActiveNav(name) {
  $$(".main-nav a").forEach((link) => link.classList.toggle("active", link.dataset.nav === name));
}

function formatDate(value) {
  if (!value) return "开放式计划";
  return new Intl.DateTimeFormat("zh-CN", { dateStyle: "medium" }).format(new Date(value));
}

function statusLabel(status) {
  return {
    draft: "草稿",
    active: "执行中",
    paused: "已暂停",
    completed: "已完成",
    archived: "已归档",
    locked: "未开放",
    available: "可开始",
    in_progress: "进行中",
    awaiting_assessment: "待验证",
    not_started: "未开始",
    suggested: "待处理",
    accepted: "已接受",
    dismissed: "已忽略",
    mastered: "已掌握",
    partial: "部分掌握",
    not_mastered: "尚未掌握",
    needs_review: "需复习",
  }[status] || status;
}

function animateNumber(element) {
  const target = Number(element.dataset.count || 0);
  const suffix = element.dataset.suffix || "";
  if (reducedMotion.matches) {
    element.textContent = `${target}${suffix}`;
    return;
  }
  const started = performance.now();
  const duration = 520;
  const tick = (now) => {
    const progress = Math.min((now - started) / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    element.textContent = `${Math.round(target * eased)}${suffix}`;
    if (progress < 1) requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}

function animateProgressBars(root = document) {
  requestAnimationFrame(() => {
    root.querySelectorAll("[data-progress]").forEach((bar) => {
      bar.style.width = `${bar.dataset.progress}%`;
    });
  });
}

async function loadSession() {
  try {
    state.user = await api("/api/v1/auth/me");
    showAuthenticated();
    await navigate();
  } catch (error) {
    showAuth();
  }
}

async function loadDashboard() {
  setLoading(true, false);
  renderDashboardSkeleton();
  try {
    const [page, analytics] = await Promise.all([
      api("/api/v1/learning-plans?limit=100"),
      api("/api/v1/analytics?days=14"),
    ]);
    state.plans = page.items;
    state.analytics = analytics;
    $("#dashboardGreeting").textContent = `${state.user.display_name}，继续推进你的学习。`;
    const active = state.plans.filter((plan) => plan.status === "active").length;
    const tasks = analytics.total_tasks;
    const completed = analytics.completed_tasks;
    $("#dashboardMetrics").innerHTML = `
      <div class="metric">
        <div class="metric-head"><span>执行中的路径</span><span class="metric-icon"><svg><use href="#icon-target"></use></svg></span></div>
        <strong data-count="${active}">0</strong><small>保持当前节奏</small>
      </div>
      <div class="metric">
        <div class="metric-head"><span>已完成任务</span><span class="metric-icon"><svg><use href="#icon-check"></use></svg></span></div>
        <strong data-count="${completed}">0</strong><small>每个完成都有记录</small>
      </div>
      <div class="metric">
        <div class="metric-head"><span>任务完成率</span><span class="metric-icon"><svg><use href="#icon-chart"></use></svg></span></div>
        <strong data-count="${tasks ? Math.round(completed / tasks * 100) : 0}" data-suffix="%">0%</strong><small>基于全部学习路径</small>
      </div>
    `;
    $$("#dashboardMetrics [data-count]").forEach(animateNumber);
    renderPlanList();
    await loadDashboardNextAction();
  } catch (error) {
    showToast(error.message, true);
  } finally {
    setLoading(false);
  }
}

async function loadDashboardNextAction() {
  const activePlan = state.plans.find((plan) => plan.status === "active");
  if (!activePlan) {
    $("#dashboardNext").innerHTML = `
      <div class="next-action-copy">
        <span class="eyebrow">下一步</span>
        <h2>${state.plans.length ? "当前没有执行中的计划" : "先创建一份学习计划"}</h2>
        <p>${state.plans.length ? "恢复或创建计划后，这里会显示可执行的下一步任务。" : "明确目标后，系统会生成可编辑和确认的结构化路径。"}</p>
      </div>
      <a class="primary-link" href="${state.plans.length ? "#plans" : "#create"}">${state.plans.length ? "查看计划" : "创建计划"}</a>`;
    return;
  }
  const plan = await api(`/api/v1/learning-plans/${activePlan.id}`);
  const recommendations = await api(`/api/v1/learning-plans/${activePlan.id}/recommendations`);
  const recommendation = recommendations.find((item) => item.status === "suggested");
  $("#dashboardNext").innerHTML = `
    <div class="next-action-copy">
      <span class="eyebrow">当前计划 · ${escapeHtml(activePlan.topic)}</span>
      <h2>${escapeHtml(activePlan.title)}</h2>
      <p>${recommendation ? escapeHtml(recommendation.reason) : "当前路径没有待执行任务，可查看计划历史或完成阶段验证。"}</p>
    </div>
    <a class="primary-link" href="#plan/${encodeURIComponent(plan.id)}">
      ${recommendation ? "查看下一步" : "查看学习路径"}
      <svg aria-hidden="true"><use href="#icon-arrow"></use></svg>
    </a>`;
}

function renderDashboardSkeleton() {
  $("#dashboardGreeting").textContent = "正在整理你的学习进度";
  $("#dashboardMetrics").innerHTML = Array.from({ length: 3 }, () => `
    <div class="metric skeleton-card" aria-hidden="true">
      <span class="skeleton-line short"></span>
      <span class="skeleton-value"></span>
      <span class="skeleton-line"></span>
    </div>`).join("");
  $("#planList").innerHTML = Array.from({ length: 2 }, () => `
    <div class="plan-card skeleton-card" aria-hidden="true">
      <span class="skeleton-line title"></span>
      <span class="skeleton-line"></span>
      <span class="skeleton-line short"></span>
    </div>`).join("");
  $("#dashboardNext").innerHTML = '<div class="next-action-copy"><span class="skeleton-line short"></span><span class="skeleton-line title"></span></div>';
}

function renderPlanList() {
  if (!state.plans.length) {
    $("#planList").innerHTML = `
      <div class="empty-state">
        <div class="empty-icon"><svg><use href="#icon-book"></use></svg></div>
        <h3>还没有学习路径</h3>
        <p>从一个具体目标开始，先生成一份可执行的结构化草稿。</p>
        <a class="primary-link" href="#create">创建第一份计划</a>
      </div>`;
    return;
  }
  $("#planList").innerHTML = state.plans.map((plan, index) => {
    const progress = plan.task_count ? Math.round(plan.completed_task_count / plan.task_count * 100) : 0;
    return `
      <a class="plan-card" style="--card-index:${index}" href="#plan/${encodeURIComponent(plan.id)}">
        <div class="plan-card-head">
          <div>
            <h3>${escapeHtml(plan.title)}</h3>
            <p>${escapeHtml(plan.topic)} · 版本 ${plan.current_version} · 更新于 ${formatDate(plan.updated_at)}</p>
          </div>
          <span class="status-pill ${escapeHtml(plan.status)}">${statusLabel(plan.status)}</span>
        </div>
        <div class="plan-card-footer">
          <div class="progress-copy">
            <span>${plan.completed_task_count}/${plan.task_count} 项任务</span>
            <span>${progress}%</span>
          </div>
          <div class="progress-track"><i data-progress="${progress}"></i></div>
        </div>
      </a>`;
  }).join("");
  animateProgressBars($("#planList"));
}

async function showDashboard() {
  hideViews();
  revealView("dashboardView");
  setActiveNav("dashboard");
  await loadDashboard();
}

function showCreate() {
  hideViews();
  revealView("createView");
  setActiveNav("create");
}

async function showPlan(planId) {
  hideViews();
  revealView("planView");
  setActiveNav("dashboard");
  setLoading(true);
  try {
    const [plan, recommendations] = await Promise.all([
      api(`/api/v1/learning-plans/${planId}`),
      api(`/api/v1/learning-plans/${planId}/recommendations`).catch(() => []),
    ]);
    state.plan = plan;
    state.recommendations = recommendations;
    renderPlan();
  } catch (error) {
    showToast(error.message, true);
    location.hash = "#dashboard";
  } finally {
    setLoading(false);
  }
}

function showAccount() {
  hideViews();
  revealView("accountView");
  setActiveNav("account");
  $("#profileForm [name=display_name]").value = state.user.display_name;
}

async function showPlans() {
  hideViews();
  revealView("plansView");
  setActiveNav("plans");
  setLoading(true, false);
  try {
    const page = await api("/api/v1/learning-plans?limit=100");
    state.plans = page.items;
    renderAllPlans();
  } catch (error) {
    showToast(error.message, true);
  } finally {
    setLoading(false);
  }
}

function renderAllPlans() {
  const status = $("#planStatusFilter").value;
  const plans = status ? state.plans.filter((plan) => plan.status === status) : state.plans;
  if (!plans.length) {
    $("#allPlanList").innerHTML = `
      <div class="empty-state">
        <div class="empty-icon"><svg><use href="#icon-target"></use></svg></div>
        <h3>${status ? "没有符合筛选条件的计划" : "还没有学习计划"}</h3>
        <p>${status ? "切换状态筛选查看其他计划。" : "从一个具体目标开始创建学习路径。"}</p>
        ${status ? "" : '<a class="primary-link" href="#create">创建学习计划</a>'}
      </div>`;
    return;
  }
  $("#allPlanList").innerHTML = plans.map((plan, index) => {
    const progress = plan.task_count
      ? Math.round(plan.completed_task_count / plan.task_count * 100)
      : 0;
    return `
      <article class="plan-card management-card" style="--card-index:${index}">
        <div class="plan-card-head">
          <div>
            <h3>${escapeHtml(plan.title)}</h3>
            <p>${escapeHtml(plan.topic)} · 版本 ${plan.current_version} · 更新于 ${formatDate(plan.updated_at)}</p>
          </div>
          <span class="status-pill ${escapeHtml(plan.status)}">${statusLabel(plan.status)}</span>
        </div>
        <div class="plan-card-footer">
          <div class="progress-copy"><span>${plan.completed_task_count}/${plan.task_count} 项任务</span><span>${progress}%</span></div>
          <div class="progress-track"><i data-progress="${progress}"></i></div>
          <div class="card-actions">
            <a class="small-button" href="#plan/${encodeURIComponent(plan.id)}">查看路径</a>
            ${plan.status === "active" ? `<button class="small-button" data-plan-action="pause" data-plan-id="${plan.id}">暂停</button>` : ""}
            ${plan.status === "paused" ? `<button class="small-button" data-plan-action="resume" data-plan-id="${plan.id}">恢复</button>` : ""}
            ${["active", "paused", "draft"].includes(plan.status) ? `<button class="small-button" data-plan-action="archive" data-plan-id="${plan.id}">归档</button>` : ""}
            <button class="small-button danger-text" data-plan-action="delete" data-plan-id="${plan.id}">删除</button>
          </div>
        </div>
      </article>`;
  }).join("");
  animateProgressBars($("#allPlanList"));
  $$("[data-plan-action]").forEach((button) => {
    button.addEventListener("click", () => handlePlanAction(button.dataset.planAction, button.dataset.planId));
  });
}

async function handlePlanAction(action, planId) {
  if (action === "delete") {
    const confirmed = await askConfirm("删除学习计划", "该计划及其版本、评估和推荐记录将被删除。");
    if (!confirmed) return;
    setLoading(true);
    try {
      await api(`/api/v1/learning-plans/${planId}`, { method: "DELETE" });
      state.plans = state.plans.filter((item) => item.id !== planId);
      renderAllPlans();
      showToast("学习计划已删除");
    } catch (error) {
      showToast(error.message, true);
    } finally {
      setLoading(false);
    }
    return;
  }
  if (action === "archive") {
    const confirmed = await askConfirm("归档学习计划", "归档后计划会保留全部历史记录，但不再出现在当前学习路径中。");
    if (!confirmed) return;
  }
  setLoading(true);
  try {
    const updated = await api(`/api/v1/learning-plans/${planId}/${action}`, { method: "POST" });
    state.plans = await api("/api/v1/learning-plans?limit=100").then((page) => page.items);
    renderAllPlans();
    showToast(action === "pause" ? "计划已暂停" : action === "resume" ? "计划已恢复" : "计划已归档");
    return updated;
  } catch (error) {
    showToast(error.message, true);
  } finally {
    setLoading(false);
  }
}

async function showAssessments() {
  hideViews();
  revealView("assessmentsView");
  setActiveNav("assessments");
  setLoading(true, false);
  try {
    const analytics = await api("/api/v1/analytics?days=90");
    state.analytics = analytics;
    $("#assessmentSummary").innerHTML = `
      <div class="metric"><div class="metric-head"><span>阶段验证</span><span class="metric-icon"><svg><use href="#icon-check"></use></svg></span></div><strong>${analytics.assessment_count}</strong><small>全部历史提交</small></div>
      <div class="metric"><div class="metric-head"><span>已掌握</span><span class="metric-icon"><svg><use href="#icon-target"></use></svg></span></div><strong>${analytics.mastered_assessment_count}</strong><small>以验证结果计数</small></div>
      <div class="metric"><div class="metric-head"><span>需复习知识点</span><span class="metric-icon"><svg><use href="#icon-book"></use></svg></span></div><strong>${analytics.knowledge_mastery.filter((item) => item.status === "needs_review").length}</strong><small>基于已有评估证据</small></div>`;
    $("#assessmentHistory").innerHTML = analytics.assessment_history.length
      ? analytics.assessment_history.map((item) => `
        <article class="record-item">
          <div><strong>${escapeHtml(item.plan_title)} · ${escapeHtml(item.stage_title)}</strong><p>${escapeHtml(item.evidence || "未填写验证说明")}</p></div>
          <div class="record-meta">
            <span>${new Intl.DateTimeFormat("zh-CN", { dateStyle: "medium" }).format(new Date(item.created_at))}</span>
            <span class="status-pill ${item.result}">${statusLabel(item.result)}</span>
            <button class="small-button" data-ai-feedback="${item.assessment_id}">AI 反馈</button>
          </div>
        </article>`).join("")
      : '<div class="inline-empty">还没有阶段验证记录。完成当前阶段全部任务后即可提交。</div>';
    $("#knowledgeMastery").innerHTML = analytics.knowledge_mastery.length
      ? analytics.knowledge_mastery.map((item) => `
        <div class="mastery-item">
          <span>${escapeHtml(item.knowledge_key)}</span>
          <span class="status-pill ${item.status}">${statusLabel(item.status)}</span>
        </div>`).join("")
      : '<div class="inline-empty">评估后会显示知识点掌握状态；任务完成不会被当作掌握。</div>';
    $("#assessmentAiFeedback").hidden = true;
    $$("[data-ai-feedback]").forEach((button) => {
      button.addEventListener("click", () => requestAssessmentFeedback(button.dataset.aiFeedback));
    });
  } catch (error) {
    showToast(error.message, true);
  } finally {
    setLoading(false);
  }
}

async function requestAssessmentFeedback(assessmentId) {
  const assessment = state.analytics.assessment_history.find(
    (item) => item.assessment_id === assessmentId,
  );
  if (!assessment) return;
  const container = $("#assessmentAiFeedback");
  container.hidden = false;
  container.innerHTML = '<p class="field-help">正在生成评估反馈...</p>';
  try {
    const response = await api("/api/v1/ai/assessments/feedback", {
      method: "POST",
      headers: { "Idempotency-Key": `assessment-${assessmentId}-${crypto.randomUUID()}` },
      body: JSON.stringify({
        plan_title: assessment.plan_title,
        stage_title: assessment.stage_title,
        result: assessment.result,
        evidence: assessment.evidence,
      }),
    });
    const result = response.result;
    container.innerHTML = `
      <div class="section-heading compact">
        <div><span class="eyebrow">AI 评估反馈</span><h2>${escapeHtml(assessment.stage_title)}</h2></div>
      </div>
      <p>${escapeHtml(result.summary)}</p>
      <div class="ai-result-grid">
        <section><h3>待加强</h3><ul>${(result.weak_points.length ? result.weak_points : ["暂无明确薄弱点"]).map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul></section>
        <section><h3>复习建议</h3><ul>${result.review_suggestions.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul></section>
        <section><h3>下一步</h3><ul>${result.next_actions.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul></section>
      </div>
      <p class="field-help">${escapeHtml(result.boundary_note)} · ${escapeHtml(response.execution.provider_name)}</p>`;
  } catch (error) {
    container.innerHTML = `<p class="error-text">${escapeHtml(error.message)}</p>`;
  }
}

async function showAnalytics() {
  hideViews();
  revealView("analyticsView");
  setActiveNav("analytics");
  setLoading(true, false);
  try {
    const days = Number($("#analyticsDays").value);
    const analytics = await api(`/api/v1/analytics?days=${days}`);
    state.analytics = analytics;
    renderAnalytics(analytics);
  } catch (error) {
    showToast(error.message, true);
  } finally {
    setLoading(false);
  }
}

function renderAnalytics(analytics) {
  $("#analyticsMetrics").innerHTML = `
    <div class="metric"><div class="metric-head"><span>实际投入</span><span class="metric-icon"><svg><use href="#icon-clock"></use></svg></span></div><strong>${analytics.recorded_minutes}</strong><small>已记录的分钟数</small></div>
    <div class="metric"><div class="metric-head"><span>完成率</span><span class="metric-icon"><svg><use href="#icon-chart"></use></svg></span></div><strong>${analytics.task_completion_rate}%</strong><small>${analytics.completed_tasks}/${analytics.total_tasks} 项任务</small></div>
    <div class="metric"><div class="metric-head"><span>执行中计划</span><span class="metric-icon"><svg><use href="#icon-target"></use></svg></span></div><strong>${analytics.active_plans}</strong><small>另有 ${analytics.paused_plans} 份暂停</small></div>`;
  const hasTime = analytics.daily_trend.some((point) => point.recorded_minutes > 0);
  const maxMinutes = Math.max(...analytics.daily_trend.map((point) => point.recorded_minutes), 1);
  $("#learningTrend").innerHTML = hasTime
    ? `<div class="bars">${analytics.daily_trend.map((point) => `
        <div class="bar-column" title="${point.day}：${point.recorded_minutes} 分钟">
          <span>${point.recorded_minutes || ""}</span>
          <i style="height:${Math.max(4, point.recorded_minutes / maxMinutes * 100)}%"></i>
          <small>${new Intl.DateTimeFormat("zh-CN", { month: "numeric", day: "numeric" }).format(new Date(point.day))}</small>
        </div>`).join("")}</div>`
    : '<div class="inline-empty">还没有记录实际学习时间。完成任务时填写分钟数后，这里会显示真实趋势。</div>';
  const pending = analytics.total_tasks - analytics.completed_tasks - analytics.in_progress_tasks;
  $("#taskDistribution").innerHTML = analytics.total_tasks
    ? `<div class="distribution-bar"><i class="done" style="width:${analytics.completed_tasks / analytics.total_tasks * 100}%"></i><i class="doing" style="width:${analytics.in_progress_tasks / analytics.total_tasks * 100}%"></i></div>
       <div class="distribution-legend"><span><i class="done"></i>已完成 ${analytics.completed_tasks}</span><span><i class="doing"></i>进行中 ${analytics.in_progress_tasks}</span><span><i class="todo"></i>未开始 ${Math.max(pending, 0)}</span></div>`
    : '<div class="inline-empty">尚无任务状态数据。</div>';
  $("#planRisks").innerHTML = analytics.plan_risks.length
    ? analytics.plan_risks.map((item) => `
      <article class="record-item">
        <div><strong>${escapeHtml(item.plan_title)}</strong><p>${escapeHtml(item.explanation)}</p></div>
        <span class="status-pill ${item.risk === "behind" ? "failed" : "completed"}">${item.risk === "behind" ? "需调整" : item.risk === "on_track" ? "进度正常" : "开放式"}</span>
      </article>`).join("")
    : '<div class="inline-empty">当前没有需要计算偏差的执行中计划。</div>';
  $("#analyticsFeedback").innerHTML = analytics.feedback.map((item) => `<p>${escapeHtml(item)}</p>`).join("");
}

async function showKnowledge() {
  hideViews();
  revealView("knowledgeView");
  setActiveNav("knowledge");
  setLoading(true, false);
  try {
    const query = $("#knowledgeSearch").value.trim();
    const graph = await api(`/api/v1/knowledge/graph${query ? `?topic=${encodeURIComponent(query)}` : ""}`);
    state.knowledge = graph;
    renderKnowledge(graph);
  } catch (error) {
    showToast(error.message, true);
  } finally {
    setLoading(false);
  }
}

function renderKnowledge(graph) {
  if (!graph.nodes.length) {
    $("#knowledgeGraph").innerHTML = '<div class="empty-state inline-empty"><h3>没有匹配的知识点</h3><p>换一个主题关键词重试。</p></div>';
    return;
  }
  const nodeById = new Map(graph.nodes.map((node) => [node.id, node]));
  $("#knowledgeGraph").innerHTML = graph.nodes.map((node) => {
    const prerequisites = graph.relations
      .filter((relation) => relation.target_node_id === node.id && relation.relation_type === "prerequisite")
      .map((relation) => nodeById.get(relation.source_node_id)?.name)
      .filter(Boolean);
    return `
      <article class="knowledge-card">
        <div class="knowledge-card-head">
          <span class="status-pill">${escapeHtml(node.topic)}</span>
          <span class="difficulty">${node.difficulty}</span>
        </div>
        <h2>${escapeHtml(node.name)}</h2>
        <p>${escapeHtml(node.description)}</p>
        <div class="knowledge-objectives">${node.objectives.map((item) => `<span>${escapeHtml(item)}</span>`).join("")}</div>
        <small>${prerequisites.length ? `前置：${prerequisites.map(escapeHtml).join("、")}` : "无前置知识点"}</small>
      </article>`;
  }).join("");
}

function renderPlan() {
  const plan = state.plan;
  const current = plan.current_path;
  const completed = current.stages.flatMap((stage) => stage.tasks).filter((task) => task.status === "completed").length;
  const total = current.stages.flatMap((stage) => stage.tasks).length;
  $("#planHeader").innerHTML = `
    <div class="plan-header">
      <div>
        <p class="eyebrow">${escapeHtml(plan.goal.topic)} · 路径版本 ${current.version_number}</p>
        <h1>${escapeHtml(plan.title)}</h1>
        <p>${escapeHtml(plan.goal.goal_statement)}</p>
        <div class="goal-summary">
          <span>${statusLabel(plan.status)}</span>
          <span>${completed}/${total} 项任务</span>
          <span>每周 ${plan.goal.weekly_minutes} 分钟</span>
          <span>目标日期：${formatDate(plan.goal.target_date)}</span>
        </div>
      </div>
      <div class="plan-actions">
        ${plan.status === "draft" ? '<button class="primary-button" id="confirmPlanButton"><svg aria-hidden="true"><use href="#icon-play"></use></svg>确认并开始</button>' : ""}
        ${["active", "paused"].includes(plan.status) ? '<button class="secondary-button" data-plan-detail-action="adjust-schedule">调整安排</button>' : ""}
        ${plan.status === "active" ? '<button class="secondary-button" data-plan-detail-action="pause">暂停计划</button>' : ""}
        ${plan.status === "paused" ? '<button class="primary-button" data-plan-detail-action="resume"><svg aria-hidden="true"><use href="#icon-play"></use></svg>恢复计划</button>' : ""}
        ${["active", "paused", "draft"].includes(plan.status) ? '<button class="secondary-button" data-plan-detail-action="archive">归档</button>' : ""}
        <button class="danger-button" data-plan-detail-action="delete">删除</button>
        <a class="secondary-link" href="#dashboard"><svg aria-hidden="true"><use href="#icon-arrow-left"></use></svg>返回工作台</a>
      </div>
    </div>`;
  $("#planWarnings").innerHTML = (plan.warnings || []).map((warning) => `<p>${escapeHtml(warning)}</p>`).join("");
  $("#pathContent").innerHTML = `<div class="stage-list">${current.stages.map(renderStage).join("")}</div>`;
  renderAdjustments();
  renderRecommendations();
  $("#versionHistory").innerHTML = plan.version_history.slice().reverse().map((version) => `
    <div class="version-item">
      <strong>v${version.version_number} · ${escapeHtml(version.change_reason)}</strong>
      <span>${version.task_count} 项</span>
    </div>`).join("");
  const confirmButton = $("#confirmPlanButton");
  if (confirmButton) confirmButton.addEventListener("click", confirmPlan);
  $$("[data-plan-detail-action]").forEach((button) => {
    button.addEventListener("click", () => handlePlanDetailAction(button.dataset.planDetailAction));
  });
}

function renderStage(stage) {
  const canInteract = stage.status === "available" || stage.status === "in_progress";
  return `
    <details class="stage ${escapeHtml(stage.status)}" ${stage.position === 0 || stage.status !== "locked" ? "open" : ""}>
      <summary>
        <span class="stage-number">${String(stage.position + 1).padStart(2, "0")}</span>
        <span class="stage-title"><h3>${escapeHtml(stage.title)}</h3><p>${escapeHtml(stage.objective)}</p></span>
        <span class="status-pill ${escapeHtml(stage.status)}">${statusLabel(stage.status)}</span>
      </summary>
      <div class="task-list">
        ${stage.tasks.map((task) => renderTask(task, canInteract)).join("")}
      </div>
      ${stage.status === "awaiting_assessment" ? renderAssessment(stage) : ""}
    </details>`;
}

function renderTask(task, canInteract) {
  let action = "";
  if (canInteract && task.status === "not_started") {
    action = `<button class="small-button" data-start-task="${task.id}"><svg aria-hidden="true"><use href="#icon-play"></use></svg>开始任务</button>`;
  } else if (canInteract && task.status === "in_progress") {
    action = `<button class="small-button" data-complete-task="${task.id}"><svg aria-hidden="true"><use href="#icon-check"></use></svg>完成任务</button>`;
  } else {
    action = `<span class="status-pill ${escapeHtml(task.status)}">${statusLabel(task.status)}</span>`;
  }
  return `
    <article class="task-row">
      <div>
        <h4>${escapeHtml(task.title)}</h4>
        <p>${escapeHtml(task.description)}</p>
        <div class="task-meta">
          <span>${task.estimated_minutes} 分钟</span>
          <span>完成标准：${escapeHtml(task.completion_criteria)}</span>
          ${task.notes ? "<span>已有学习笔记</span>" : ""}
          ${task.knowledge_keys?.length ? `<span>${task.knowledge_keys.length} 个知识点</span>` : ""}
        </div>
      </div>
      <div class="task-actions">
        <button class="small-button" data-task-detail="${task.id}">任务详情</button>
        ${action}
      </div>
    </article>`;
}

function renderAssessment(stage) {
  return `
    <form class="assessment-box" data-assessment-stage="${stage.id}">
      <h4>阶段验证</h4>
      <div class="radio-row">
        <label><input type="radio" name="result" value="mastered" checked /> 已掌握</label>
        <label><input type="radio" name="result" value="partial" /> 部分掌握</label>
        <label><input type="radio" name="result" value="not_mastered" /> 尚未掌握</label>
      </div>
      <label>验证说明<textarea name="evidence" rows="2" maxlength="4000" placeholder="写出实践结果、自评依据或待改进问题"></textarea></label>
      <button class="primary-button" type="submit">提交阶段验证</button>
    </form>`;
}

function renderAdjustments() {
  const suggestions = state.plan.adjustments.filter((item) => item.status === "suggested");
  $("#adjustmentCount").textContent = suggestions.length;
  if (!suggestions.length) {
    $("#adjustmentList").innerHTML = '<p class="field-help">完成阶段验证后，这里会出现下一步建议。</p>';
  } else {
    $("#adjustmentList").innerHTML = suggestions.map((item) => `
      <article class="adjustment">
        <h3>${escapeHtml(item.title)}</h3>
        <p>${escapeHtml(item.rationale)}</p>
        <div class="adjustment-actions">
          <button class="small-button" data-apply-adjustment="${item.id}"><svg aria-hidden="true"><use href="#icon-check"></use></svg>应用建议</button>
          <button class="small-button" data-dismiss-adjustment="${item.id}"><svg aria-hidden="true"><use href="#icon-x"></use></svg>暂不采用</button>
        </div>
      </article>`).join("");
  }

  $$("[data-start-task]").forEach((button) => button.addEventListener("click", () => startTask(button.dataset.startTask)));
  $$("[data-complete-task]").forEach((button) => button.addEventListener("click", () => openNoteDialog(button.dataset.completeTask)));
  $$("[data-assessment-stage]").forEach((form) => form.addEventListener("submit", submitAssessment));
  $$("[data-apply-adjustment]").forEach((button) => button.addEventListener("click", () => adjustPlan(button.dataset.applyAdjustment, "apply")));
  $$("[data-dismiss-adjustment]").forEach((button) => button.addEventListener("click", () => adjustPlan(button.dataset.dismissAdjustment, "dismiss")));
  $$("[data-task-detail]").forEach((button) => button.addEventListener("click", () => openTaskDialog(button.dataset.taskDetail)));
}

function renderRecommendations() {
  const container = $("#recommendationList");
  if (!container) return;
  const suggestions = state.recommendations.filter((item) => item.status === "suggested");
  container.innerHTML = suggestions.length
    ? suggestions.map((item) => `
      <article class="recommendation">
        <div>
          <h3>${escapeHtml(item.title)}</h3>
          <p>${escapeHtml(item.reason)}</p>
          <div class="recommendation-basis">${item.basis.map((basis) => `<span>${escapeHtml(basis)}</span>`).join("")}</div>
        </div>
        <div class="adjustment-actions">
          <button class="small-button" data-accept-recommendation="${item.id}">接受</button>
          <button class="small-button" data-dismiss-recommendation="${item.id}">忽略</button>
        </div>
      </article>`).join("")
    : '<p class="field-help">当前没有新的可执行推荐。</p>';
  $$("[data-accept-recommendation]").forEach((button) => {
    button.addEventListener("click", () => respondRecommendation(button.dataset.acceptRecommendation, "accept"));
  });
  $$("[data-dismiss-recommendation]").forEach((button) => {
    button.addEventListener("click", () => respondRecommendation(button.dataset.dismissRecommendation, "dismiss"));
  });
}

async function respondRecommendation(recommendationId, action) {
  setLoading(true);
  try {
    const updated = await api(
      `/api/v1/learning-plans/recommendations/${recommendationId}/${action}`,
      { method: "POST" },
    );
    state.recommendations = state.recommendations.map((item) => item.id === updated.id ? updated : item);
    renderRecommendations();
    showToast(action === "accept" ? "已接受推荐" : "已忽略推荐");
  } catch (error) {
    showToast(error.message, true);
  } finally {
    setLoading(false);
  }
}

async function handlePlanDetailAction(action) {
  if (action === "adjust-schedule") {
    openScheduleDialog();
    return;
  }
  if (action === "delete") {
    const confirmed = await askConfirm("删除学习计划", "该计划及全部版本、评估和推荐记录将被永久删除。");
    if (!confirmed) return;
    setLoading(true);
    try {
      await api(`/api/v1/learning-plans/${state.plan.id}`, { method: "DELETE" });
      showToast("学习计划已删除");
      location.hash = "#plans";
    } catch (error) {
      showToast(error.message, true);
    } finally {
      setLoading(false);
    }
    return;
  }
  if (action === "archive") {
    const confirmed = await askConfirm("归档学习计划", "归档后仍保留历史记录，但不再作为当前执行计划。");
    if (!confirmed) return;
  }
  await mutatePlan(`/${action}`, { method: "POST" }, action === "pause" ? "计划已暂停" : action === "resume" ? "计划已恢复" : "计划已归档");
}

function openScheduleDialog() {
  const form = $("#scheduleForm");
  form.reset();
  form.weekly_minutes.value = state.plan.goal.weekly_minutes;
  form.target_date.value = state.plan.goal.target_date || "";
  $("#scheduleCurrentHint").textContent = `当前版本 v${state.plan.current_path.version_number}，提交将以该版本为基准。`;
  $("#scheduleDialog").showModal();
}

async function submitScheduleAdjustment() {
  const form = $("#scheduleForm");
  const data = new FormData(form);
  setLoading(true);
  try {
    state.plan = await api(`/api/v1/learning-plans/${state.plan.id}/adjustments/schedule`, {
      method: "POST",
      body: JSON.stringify({
        expected_version: state.plan.current_path.version_number,
        weekly_minutes: Number(data.get("weekly_minutes")),
        target_date: data.get("target_date") || null,
        reason: data.get("reason"),
        trim_optional: data.get("trim_optional") === "on",
      }),
    });
    state.recommendations = await api(
      `/api/v1/learning-plans/${state.plan.id}/recommendations`,
    ).catch(() => []);
    $("#scheduleDialog").close();
    renderPlan();
    showToast("已创建新的学习安排版本");
  } catch (error) {
    showToast(error.message, true);
  } finally {
    setLoading(false);
  }
}

async function startTask(taskId) {
  await mutatePlan(`/tasks/${taskId}/start`, { method: "POST" }, "任务已开始");
}

function openNoteDialog(taskId) {
  state.pendingTaskId = taskId;
  $("#noteForm").reset();
  $("#noteDialog").showModal();
}

async function completeTask() {
  if (!state.pendingTaskId) return;
  const note = $("#noteForm [name=note]").value.trim();
  const actualMinutes = Number($("#noteForm [name=actual_minutes]").value);
  await mutatePlan(
    `/tasks/${state.pendingTaskId}/complete`,
    {
      method: "POST",
      body: JSON.stringify({
        note,
        actual_minutes: actualMinutes > 0 ? actualMinutes : null,
      }),
    },
    "任务已完成",
  );
}

function findTask(taskId) {
  return state.plan?.current_path?.stages
    .flatMap((stage) => stage.tasks)
    .find((task) => task.id === taskId);
}

async function openTaskDialog(taskId) {
  const task = findTask(taskId);
  if (!task) return;
  state.taskContext = { planId: state.plan.id, task };
  $("#taskDialogTitle").textContent = task.title;
  const dependencies = task.depends_on_task_ids
    .map((dependencyId) => findTask(dependencyId)?.title)
    .filter(Boolean);
  $("#taskDialogContent").innerHTML = `
    <div class="task-detail-summary">
      <span class="status-pill ${escapeHtml(task.status)}">${statusLabel(task.status)}</span>
      <span>${task.estimated_minutes} 分钟</span>
      <span>${task.knowledge_keys?.length || 0} 个知识点</span>
    </div>
    <section><h3>学习目标</h3><p>${escapeHtml(task.objective)}</p></section>
    <section><h3>任务说明</h3><p>${escapeHtml(task.description)}</p></section>
    <section><h3>完成标准</h3><p>${escapeHtml(task.completion_criteria)}</p></section>
    <section><h3>前置任务</h3><p>${dependencies.length ? dependencies.map(escapeHtml).join("、") : "无前置任务"}</p></section>
    <section><h3>关联知识点</h3><div class="knowledge-objectives">${(task.knowledge_keys || []).map((item) => `<span>${escapeHtml(item)}</span>`).join("") || "<span>暂未关联</span>"}</div></section>`;
  $("#taskNotesForm [name=notes]").value = task.notes || "";
  $("#taskAssistance").innerHTML = '<p class="field-help">AI 只提供与当前任务相关的解释和练习建议，不会修改学习路径。</p>';
  $("#taskDialog").showModal();
  await loadTaskResources();
}

async function loadTaskResources() {
  if (!state.taskContext) return;
  const { planId, task } = state.taskContext;
  $("#taskResources").innerHTML = '<p class="field-help">正在加载资源...</p>';
  try {
    const resources = await api(`/api/v1/resources/tasks/${planId}/${task.id}`);
    $("#taskResources").innerHTML = resources.length
      ? resources.map((resource) => `
        <article class="resource-item">
          <div><strong>${escapeHtml(resource.title)}</strong><p>${escapeHtml(resource.source_name || resource.resource_type)} · ${resource.verification_status === "verified" ? "已验证" : "未验证"}</p></div>
          ${resource.url ? `<a class="small-button" href="${escapeHtml(resource.url)}" target="_blank" rel="noopener noreferrer">打开</a>` : ""}
        </article>`).join("")
      : '<div class="inline-empty">当前任务还没有关联资源。</div>';
  } catch (error) {
    $("#taskResources").innerHTML = `<p class="field-help">${escapeHtml(error.message)}</p>`;
  }
}

async function saveTaskNotes() {
  if (!state.taskContext) return;
  const { planId, task } = state.taskContext;
  const notes = $("#taskNotesForm [name=notes]").value.trim();
  setLoading(true);
  try {
    state.plan = await api(`/api/v1/learning-plans/${planId}/tasks/${task.id}/notes`, {
      method: "PATCH",
      body: JSON.stringify({ notes }),
    });
    state.taskContext.task = findTask(task.id);
    renderPlan();
    showToast("学习笔记已保存");
  } catch (error) {
    showToast(error.message, true);
  } finally {
    setLoading(false);
  }
}

async function assistCurrentTask() {
  if (!state.taskContext) return;
  const { task } = state.taskContext;
  const button = $("#assistTaskButton");
  button.disabled = true;
  $("#taskAssistance").innerHTML = '<p class="field-help">正在生成学习提示...</p>';
  try {
    const response = await api("/api/v1/ai/tasks/assist", {
      method: "POST",
      headers: { "Idempotency-Key": `task-${task.id}-${crypto.randomUUID()}` },
      body: JSON.stringify({
        task_title: task.title,
        objective: task.objective,
        description: task.description,
      }),
    });
    const result = response.result;
    $("#taskAssistance").innerHTML = `
      <div class="ai-result-grid">
        <section><h3>学习重点</h3><ul>${result.key_points.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul></section>
        <section><h3>解释</h3><p>${escapeHtml(result.explanation)}</p></section>
        <section><h3>示例思路</h3><p>${escapeHtml(result.example)}</p></section>
        <section><h3>自测问题</h3><ul>${result.self_check_questions.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul></section>
        <section><h3>常见错误</h3><ul>${result.common_mistakes.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul></section>
        <section><h3>练习建议</h3><p>${escapeHtml(result.practice_suggestion)}</p></section>
      </div>
      <p class="field-help">${escapeHtml(response.execution.provider_name)} · Prompt ${escapeHtml(response.execution.prompt_version)} · 本结果不会自动修改学习路径</p>`;
  } catch (error) {
    $("#taskAssistance").innerHTML = `<p class="error-text">${escapeHtml(error.message)}</p>`;
  } finally {
    button.disabled = false;
  }
}

async function createTaskResource() {
  if (!state.taskContext) return;
  const form = $("#resourceForm");
  const data = new FormData(form);
  const { planId, task } = state.taskContext;
  setLoading(true);
  try {
    const resource = await api("/api/v1/resources", {
      method: "POST",
      body: JSON.stringify({
        title: data.get("title"),
        description: "",
        resource_type: data.get("resource_type"),
        url: data.get("url") || null,
        source_name: data.get("source_name"),
        language: "zh-CN",
        difficulty: "beginner",
        knowledge_keys: task.knowledge_keys || [],
      }),
    });
    await api(`/api/v1/resources/${resource.id}/tasks/${planId}/${task.id}`, { method: "POST" });
    form.reset();
    await loadTaskResources();
    showToast("学习资源已创建并关联");
  } catch (error) {
    showToast(error.message, true);
  } finally {
    setLoading(false);
  }
}

function askConfirm(title, message) {
  if (state.confirmResolve) {
    state.confirmResolve(false);
  }
  $("#confirmDialogTitle").textContent = title;
  $("#confirmDialogMessage").textContent = message;
  $("#confirmDialog").showModal();
  return new Promise((resolve) => {
    state.confirmResolve = resolve;
  });
}

async function submitAssessment(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const stageId = form.dataset.assessmentStage;
  const data = new FormData(form);
  await mutatePlan(
    `/stages/${stageId}/assessments`,
    {
      method: "POST",
      body: JSON.stringify({
        result: data.get("result"),
        evidence: String(data.get("evidence") || ""),
      }),
    },
    "阶段验证已保存",
  );
}

async function adjustPlan(adjustmentId, action) {
  await mutatePlan(
    `/adjustments/${adjustmentId}/${action}`,
    { method: "POST" },
    action === "apply" ? "已生成新的路径版本" : "建议已暂不采用",
  );
}

async function confirmPlan() {
  await mutatePlan("/confirm", { method: "POST" }, "学习路径已开始");
}

async function mutatePlan(suffix, options, successMessage) {
  setLoading(true);
  try {
    state.plan = await api(`/api/v1/learning-plans/${state.plan.id}${suffix}`, options);
    state.recommendations = await api(
      `/api/v1/learning-plans/${state.plan.id}/recommendations`,
    ).catch(() => state.recommendations);
    renderPlan();
    showToast(successMessage);
  } catch (error) {
    showToast(error.message, true);
  } finally {
    setLoading(false);
  }
}

async function navigate() {
  if (!state.user) return showAuth();
  const hash = location.hash || "#dashboard";
  if (hash.startsWith("#plan/")) {
    await showPlan(decodeURIComponent(hash.slice(6)));
  } else if (hash === "#plans") {
    await showPlans();
  } else if (hash === "#assessments") {
    await showAssessments();
  } else if (hash === "#analytics") {
    await showAnalytics();
  } else if (hash === "#knowledge") {
    await showKnowledge();
  } else if (hash === "#create") {
    showCreate();
  } else if (hash === "#account") {
    showAccount();
  } else {
    await showDashboard();
  }
}

$$("[data-auth-tab]").forEach((button) => {
  button.addEventListener("click", () => {
    const tab = button.dataset.authTab;
    $$("[data-auth-tab]").forEach((item) => item.classList.toggle("active", item === button));
    $("#loginForm").hidden = tab !== "login";
    $("#registerForm").hidden = tab !== "register";
  });
});

$("#loginForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  setLoading(true);
  const data = new FormData(event.currentTarget);
  try {
    const session = await api("/api/v1/auth/login", {
      method: "POST",
      body: JSON.stringify({
        email: data.get("email"),
        password: data.get("password"),
      }),
    });
    state.user = session.user;
    showAuthenticated();
    location.hash = "#dashboard";
    await navigate();
    showToast("登录成功");
  } catch (error) {
    showToast(error.message, true);
  } finally {
    setLoading(false);
  }
});

$("#registerForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  setLoading(true);
  const data = new FormData(event.currentTarget);
  try {
    const session = await api("/api/v1/auth/register", {
      method: "POST",
      body: JSON.stringify({
        email: data.get("email"),
        display_name: data.get("display_name"),
        password: data.get("password"),
      }),
    });
    state.user = session.user;
    showAuthenticated();
    location.hash = "#create";
    await navigate();
    showToast("账户已创建");
  } catch (error) {
    showToast(error.message, true);
  } finally {
    setLoading(false);
  }
});

$("#logoutButton").addEventListener("click", async () => {
  try {
    await api("/api/v1/auth/logout", { method: "POST" });
  } finally {
    showAuth();
    location.hash = "";
  }
});

$("#createPlanForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = event.currentTarget;
  setLoading(true);
  const data = new FormData(form);
  const payload = {
    topic: data.get("topic"),
    goal_statement: data.get("goal_statement"),
    current_level: data.get("current_level"),
    weekly_minutes: Number(data.get("weekly_minutes")),
    target_date: data.get("target_date") || null,
    preference: data.get("preference"),
    notes: data.get("notes"),
  };
  try {
    state.pendingCreateKey ||= crypto.randomUUID();
    const plan = await api("/api/v1/learning-plans", {
      method: "POST",
      headers: { "Idempotency-Key": state.pendingCreateKey },
      body: JSON.stringify(payload),
    });
    form.reset();
    state.pendingCreateKey = null;
    location.hash = `#plan/${plan.id}`;
  } catch (error) {
    showToast(error.message, true);
  } finally {
    setLoading(false);
  }
});

$("#noteForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (event.submitter?.value !== "confirm") {
    $("#noteDialog").close();
    state.pendingTaskId = null;
    return;
  }
  $("#noteDialog").close();
  await completeTask();
});

$("#taskNotesForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  await saveTaskNotes();
});

$("#resourceForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  await createTaskResource();
});

$("#assistTaskButton").addEventListener("click", assistCurrentTask);

$("#scheduleForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  await submitScheduleAdjustment();
});

$("#closeTaskDialog").addEventListener("click", () => {
  $("#taskDialog").close();
});

$("#profileForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = new FormData(event.currentTarget);
  try {
    state.user = await api("/api/v1/auth/me", {
      method: "PATCH",
      body: JSON.stringify({ display_name: data.get("display_name") }),
    });
    $("#navUserName").textContent = state.user.display_name;
    showToast("资料已更新");
  } catch (error) {
    showToast(error.message, true);
  }
});

$("#exportButton").addEventListener("click", async () => {
  try {
    setLoading(true);
    const [plans] = await Promise.all([
      api("/api/v1/learning-plans/export"),
      api("/api/v1/auth/me"),
    ]);
    const payload = { exported_at: new Date().toISOString(), account: state.user, learning_plans: plans };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = "zhiyan-data-export.json";
    link.click();
    URL.revokeObjectURL(link.href);
  } catch (error) {
    showToast(error.message, true);
  } finally {
    setLoading(false);
  }
});

$("#deleteAccountButton").addEventListener("click", async () => {
  const confirmed = await askConfirm("永久注销账户", "这会删除账户和全部学习数据，且不可恢复。");
  if (!confirmed) return;
  try {
    await api("/api/v1/auth/me", { method: "DELETE" });
    showAuth();
    location.hash = "";
    showToast("账户已注销");
  } catch (error) {
    showToast(error.message, true);
  }
});

$("#planStatusFilter").addEventListener("change", renderAllPlans);
$("#analyticsDays").addEventListener("change", showAnalytics);
$("#knowledgeSearch").addEventListener("keydown", (event) => {
  if (event.key === "Enter") showKnowledge();
});

$("#analyzeGoalButton").addEventListener("click", async () => {
  const form = $("#createPlanForm");
  const text = form.goal_statement.value.trim();
  if (text.length < 10) {
    showToast("请先填写至少 10 个字符的学习目标", true);
    return;
  }
  const button = $("#analyzeGoalButton");
  button.disabled = true;
  $("#goalAnalysisHint").textContent = "正在解析目标...";
  try {
    const response = await api("/api/v1/ai/goals/analyze", {
      method: "POST",
      headers: { "Idempotency-Key": `goal-${crypto.randomUUID()}` },
      body: JSON.stringify({ text, topic: form.topic.value.trim() || null }),
    });
    const result = response.result;
    if (result.topic && !form.topic.value.trim()) form.topic.value = result.topic;
    if (result.current_level) form.current_level.value = result.current_level;
    if (result.weekly_minutes) form.weekly_minutes.value = result.weekly_minutes;
    const missing = result.unknown_fields.length
      ? `仍需确认：${result.unknown_fields.join("、")}`
      : "目标信息结构完整，请确认后生成路径。";
    $("#goalAnalysisHint").textContent = missing;
    showToast("目标解析完成，请检查提取结果");
  } catch (error) {
    $("#goalAnalysisHint").textContent = error.message;
    showToast(error.message, true);
  } finally {
    button.disabled = false;
  }
});

$("#confirmDialog").addEventListener("close", () => {
  if (state.confirmResolve) {
    state.confirmResolve($("#confirmDialog").returnValue === "confirm");
    state.confirmResolve = null;
  }
});

$("#sidebarToggle").addEventListener("click", () => {
  if (window.matchMedia("(max-width: 900px)").matches) {
    document.body.classList.toggle("sidebar-open");
  } else {
    document.body.classList.toggle("sidebar-collapsed");
  }
  const expanded = window.matchMedia("(max-width: 900px)").matches
    ? document.body.classList.contains("sidebar-open")
    : !document.body.classList.contains("sidebar-collapsed");
  $("#sidebarToggle").setAttribute("aria-expanded", String(expanded));
});

$("#sidebarBackdrop").addEventListener("click", () => {
  document.body.classList.remove("sidebar-open");
  $("#sidebarToggle").setAttribute("aria-expanded", "false");
});

$("#themeToggle").addEventListener("click", () => {
  const next = document.documentElement.dataset.theme === "light" ? "dark" : "light";
  document.body.classList.add("theme-changing");
  setTheme(next);
  setTimeout(() => document.body.classList.remove("theme-changing"), 300);
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") {
    document.body.classList.remove("sidebar-open");
    $("#sidebarToggle").setAttribute("aria-expanded", "false");
  }
});

$$(".main-nav a, .brand").forEach((link) => {
  link.addEventListener("click", () => {
    document.body.classList.remove("sidebar-open");
    $("#sidebarToggle").setAttribute("aria-expanded", "false");
  });
});

window.addEventListener("hashchange", navigate);
loadSession();
