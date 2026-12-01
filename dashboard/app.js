/* NEXUS Animated, Responsive 6-Module Intelligence Dashboard */

const MODULE_META = {
  executive: {
    title: "01. Executive Intelligence",
    subtitle: "Revenue, profit drivers, growth trajectory, and management KPIs",
  },
  customer: {
    title: "02. Customer Intelligence",
    subtitle: "RFM segmentation, customer lifetime value, retention, and cohort analysis",
  },
  product: {
    title: "03. Product & Inventory Intelligence",
    subtitle: "Category profitability, ABC Pareto, demand patterns, and freight burden",
  },
  predictive: {
    title: "04. Predictive Analytics",
    subtitle: "6-month revenue forecasting, leakage-free late-delivery ML, and anomaly detection",
  },
  decision: {
    title: "05. Decision Intelligence",
    subtitle: "Interactive what-if simulations, marketing funnel optimization, and recommendations",
  },
  operations: {
    title: "06. Operations Intelligence",
    subtitle: "Delivery SLA funnel, seller scorecards, review sentiment, and operational bottlenecks",
  },
};

const chartInstances = {};
let DATA = null;

function fmtCurrency(val) {
  if (val == null || isNaN(val)) return "R$ 0";
  if (val >= 1e6) return `R$ ${(val / 1e6).toFixed(2)}M`;
  if (val >= 1e3) return `R$ ${(val / 1e3).toFixed(1)}K`;
  return `R$ ${Number(val).toLocaleString("en-US", { maximumFractionDigits: 0 })}`;
}

function fmtNumber(val) {
  return Number(val || 0).toLocaleString("en-US");
}

function themeColors() {
  const isLight = document.documentElement.getAttribute("data-theme") === "light";
  return {
    text: isLight ? "#334155" : "#cbd5e1",
    muted: isLight ? "#64748b" : "#94a3b8",
    grid: isLight ? "rgba(15,23,42,0.08)" : "rgba(148,163,184,0.12)",
    tooltipBg: isLight ? "#ffffff" : "#0f172a",
    tooltipBorder: isLight ? "#cbd5e1" : "#334155",
  };
}

function getChart(id) {
  const el = document.getElementById(id);
  if (!el) return null;
  if (chartInstances[id]) {
    chartInstances[id].dispose();
  }
  const instance = echarts.init(el);
  chartInstances[id] = instance;
  return instance;
}

function animateCounter(el, target, formatter) {
  const duration = 700;
  const start = performance.now();
  function frame(now) {
    const progress = Math.min((now - start) / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    el.textContent = formatter(target * eased);
    if (progress < 1) requestAnimationFrame(frame);
    else el.textContent = formatter(target);
  }
  requestAnimationFrame(frame);
}

function renderKpis(containerId, items) {
  const root = document.getElementById(containerId);
  root.innerHTML = "";
  items.forEach((item, idx) => {
    const card = document.createElement("div");
    card.className = "kpi-card";
    card.style.animationDelay = `${idx * 60}ms`;
    card.innerHTML = `
      <div class="kpi-label">${item.label}</div>
      <div class="kpi-value" data-target="${item.raw}">0</div>
      <div class="kpi-foot ${item.tone || ""}">${item.foot}</div>
    `;
    root.appendChild(card);
    const valEl = card.querySelector(".kpi-value");
    animateCounter(valEl, item.raw, item.format);
  });
}

function renderExecutive() {
  const { kpis, monthly, regional, top_states, payment_mix } = DATA.executive;
  const c = themeColors();

  renderKpis("exec-kpis", [
    { label: "Gross GMV", raw: kpis.gross_revenue, format: fmtCurrency, foot: `Items ${fmtCurrency(kpis.items_revenue)} + Freight`, tone: "good" },
    { label: "Total Orders", raw: kpis.total_orders, format: (v) => fmtNumber(Math.round(v)), foot: `${fmtNumber(kpis.delivered_orders)} delivered`, tone: "good" },
    { label: "Unique Customers", raw: kpis.unique_customers, format: (v) => fmtNumber(Math.round(v)), foot: "Across 27 Brazilian states" },
    { label: "Avg Order Value", raw: kpis.avg_order_value, format: (v) => `R$ ${v.toFixed(2)}`, foot: "Per valid order" },
    { label: "Avg Review Score", raw: kpis.avg_review_score, format: (v) => `${v.toFixed(2)} / 5.0`, foot: "Customer satisfaction", tone: kpis.avg_review_score >= 4 ? "good" : "warn" },
    { label: "Late Delivery Rate", raw: kpis.late_delivery_pct, format: (v) => `${v.toFixed(2)}%`, foot: `Cancel rate: ${kpis.cancellation_pct}%`, tone: "warn" },
  ]);

  // Monthly GMV & Orders
  const chMonthly = getChart("chart-exec-monthly");
  chMonthly.setOption({
    animationDuration: 900,
    tooltip: { trigger: "axis", backgroundColor: c.tooltipBg, borderColor: c.tooltipBorder, textStyle: { color: c.text } },
    legend: { data: ["Gross GMV", "Orders"], textStyle: { color: c.text }, top: 0 },
    grid: { left: 60, right: 55, top: 40, bottom: 32 },
    xAxis: { type: "category", data: monthly.map((m) => m.year_month), axisLabel: { color: c.muted } },
    yAxis: [
      { type: "value", name: "GMV (R$)", axisLabel: { color: c.muted, formatter: (v) => `${(v / 1e3).toFixed(0)}k` }, splitLine: { lineStyle: { color: c.grid } } },
      { type: "value", name: "Orders", axisLabel: { color: c.muted }, splitLine: { show: false } },
    ],
    series: [
      {
        name: "Gross GMV",
        type: "bar",
        data: monthly.map((m) => m.gross_revenue),
        itemStyle: {
          borderRadius: [6, 6, 0, 0],
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: "#38bdf8" },
            { offset: 1, color: "#6366f1" },
          ]),
        },
      },
      {
        name: "Orders",
        type: "line",
        yAxisIndex: 1,
        smooth: true,
        data: monthly.map((m) => m.orders),
        lineStyle: { width: 3, color: "#34d399" },
        itemStyle: { color: "#34d399" },
      },
    ],
  });

  // Payment Mix Donut
  const chPay = getChart("chart-exec-payment");
  chPay.setOption({
    animationDuration: 900,
    tooltip: { trigger: "item", formatter: "{b}: R$ {c} ({d}%)", backgroundColor: c.tooltipBg, borderColor: c.tooltipBorder, textStyle: { color: c.text } },
    legend: { bottom: 0, textStyle: { color: c.text } },
    series: [{
      type: "pie",
      radius: ["48%", "74%"],
      center: ["50%", "44%"],
      itemStyle: { borderRadius: 8, borderColor: "transparent", borderWidth: 2 },
      label: { show: false },
      data: payment_mix.map((p) => ({ name: p.payment_type.replace("_", " ").toUpperCase(), value: p.total_value })),
      color: ["#38bdf8", "#818cf8", "#34d399", "#fbbf24", "#fb7185"],
    }],
  });

  // Regional Revenue vs Late %
  const chReg = getChart("chart-exec-region");
  chReg.setOption({
    animationDuration: 800,
    tooltip: { trigger: "axis", backgroundColor: c.tooltipBg, borderColor: c.tooltipBorder, textStyle: { color: c.text } },
    legend: { data: ["GMV", "Late Delivery %"], textStyle: { color: c.text } },
    grid: { left: 60, right: 50, top: 38, bottom: 28 },
    xAxis: { type: "category", data: regional.map((r) => r.customer_region), axisLabel: { color: c.muted } },
    yAxis: [
      { type: "value", axisLabel: { color: c.muted, formatter: (v) => `${(v / 1e6).toFixed(1)}M` }, splitLine: { lineStyle: { color: c.grid } } },
      { type: "value", axisLabel: { color: c.muted, formatter: "{value}%" }, splitLine: { show: false } },
    ],
    series: [
      { name: "GMV", type: "bar", data: regional.map((r) => r.gross_revenue), itemStyle: { color: "#38bdf8", borderRadius: [6, 6, 0, 0] } },
      { name: "Late Delivery %", type: "line", yAxisIndex: 1, smooth: true, data: regional.map((r) => r.late_pct), lineStyle: { width: 3, color: "#fb7185" }, itemStyle: { color: "#fb7185" } },
    ],
  });

  // Top 12 States
  const chStates = getChart("chart-exec-states");
  const stRev = [...top_states].reverse();
  chStates.setOption({
    animationDuration: 800,
    tooltip: { trigger: "axis", backgroundColor: c.tooltipBg, borderColor: c.tooltipBorder, textStyle: { color: c.text } },
    grid: { left: 45, right: 25, top: 16, bottom: 28 },
    xAxis: { type: "value", axisLabel: { color: c.muted, formatter: (v) => `${(v / 1e6).toFixed(1)}M` }, splitLine: { lineStyle: { color: c.grid } } },
    yAxis: { type: "category", data: stRev.map((s) => s.customer_state), axisLabel: { color: c.text } },
    series: [{
      type: "bar",
      data: stRev.map((s) => s.gross_revenue),
      itemStyle: { color: "#818cf8", borderRadius: [0, 6, 6, 0] },
    }],
  });
}

function renderCustomer() {
  const { total_unique_customers, repeat_purchase_rate_pct, avg_clv, median_clv, segments, cohorts } = DATA.customer;
  const c = themeColors();

  renderKpis("cust-kpis", [
    { label: "Unique Customers", raw: total_unique_customers, format: (v) => fmtNumber(Math.round(v)), foot: "With valid spend" },
    { label: "Repeat Purchase Rate", raw: repeat_purchase_rate_pct, format: (v) => `${v.toFixed(2)}%`, foot: "Key retention opportunity", tone: "warn" },
    { label: "Average CLV", raw: avg_clv, format: (v) => `R$ ${v.toFixed(2)}`, foot: "Mean lifetime spend", tone: "good" },
    { label: "Median CLV", raw: median_clv, format: (v) => `R$ ${v.toFixed(2)}`, foot: "Typical single-order buyer" },
  ]);

  const chRfm = getChart("chart-cust-rfm");
  chRfm.setOption({
    animationDuration: 850,
    tooltip: { trigger: "axis", backgroundColor: c.tooltipBg, borderColor: c.tooltipBorder, textStyle: { color: c.text } },
    grid: { left: 150, right: 30, top: 20, bottom: 28 },
    xAxis: { type: "value", axisLabel: { color: c.muted, formatter: (v) => `${(v / 1e6).toFixed(1)}M` }, splitLine: { lineStyle: { color: c.grid } } },
    yAxis: { type: "category", data: [...segments].reverse().map((s) => s.segment), axisLabel: { color: c.text } },
    series: [{
      name: "Total Revenue",
      type: "bar",
      data: [...segments].reverse().map((s) => s.total_revenue),
      itemStyle: { color: "#34d399", borderRadius: [0, 6, 6, 0] },
    }],
  });

  // Cohort Heatmap
  const months = ["M0", "M1", "M2", "M3", "M4", "M5", "M6", "M7"];
  const heatData = [];
  cohorts.forEach((row, y) => {
    months.forEach((m, x) => {
      if (row.months[m] !== undefined) heatData.push([x, y, row.months[m]]);
    });
  });

  const chCoh = getChart("chart-cust-cohort");
  chCoh.setOption({
    animationDuration: 800,
    tooltip: { position: "top", formatter: (p) => `${cohorts[p.value[1]].cohort} (${months[p.value[0]]}): ${p.value[2]}%`, backgroundColor: c.tooltipBg, borderColor: c.tooltipBorder, textStyle: { color: c.text } },
    grid: { left: 72, right: 20, top: 14, bottom: 38 },
    xAxis: { type: "category", data: months, axisLabel: { color: c.muted } },
    yAxis: { type: "category", data: cohorts.map((r) => r.cohort), axisLabel: { color: c.muted } },
    visualMap: { min: 0, max: 5, show: false, inRange: { color: ["#1e293b", "#0284c7", "#38bdf8", "#34d399"] } },
    series: [{
      type: "heatmap",
      data: heatData,
      label: { show: true, formatter: (p) => `${p.value[2]}%`, fontSize: 10, color: "#fff" },
    }],
  });

  document.getElementById("table-cust-segments").innerHTML = `
    <table>
      <thead><tr><th>Segment</th><th>Customers</th><th>Share</th><th>Avg Recency</th><th>Avg Frequency</th><th>Avg Spend</th><th>Total Revenue</th><th>Avg Review</th></tr></thead>
      <tbody>
        ${segments.map((s) => `
          <tr>
            <td><strong>${s.segment}</strong></td>
            <td>${fmtNumber(s.customers)}</td>
            <td>${s.share_pct}%</td>
            <td>${s.avg_recency} d</td>
            <td>${s.avg_frequency}x</td>
            <td>R$ ${s.avg_monetary.toFixed(2)}</td>
            <td>${fmtCurrency(s.total_revenue)}</td>
            <td><span class="pill ${s.avg_review >= 4 ? "good" : "warn"}">${s.avg_review}</span></td>
          </tr>
        `).join("")}
      </tbody>
    </table>
  `;
}

function renderProduct() {
  const { total_categories, total_skus, top_categories, high_freight_risk, abc_summary } = DATA.product;
  const c = themeColors();
  const classA = abc_summary.find((a) => a.abc_class === "A") || { categories: 0, total_gmv: 0 };

  renderKpis("prod-kpis", [
    { label: "Product Categories", raw: total_categories, format: (v) => fmtNumber(Math.round(v)), foot: "Translated & standardized" },
    { label: "Active SKUs", raw: total_skus, format: (v) => fmtNumber(Math.round(v)), foot: "Unique products in catalog" },
    { label: "Class A Categories", raw: classA.categories, format: (v) => fmtNumber(Math.round(v)), foot: `Drive ${fmtCurrency(classA.total_gmv)} GMV`, tone: "good" },
    { label: "Top Category GMV", raw: top_categories[0]?.total_gmv || 0, format: fmtCurrency, foot: top_categories[0]?.category_display || "" },
  ]);

  const topRev = [...top_categories].reverse();
  const chTop = getChart("chart-prod-top");
  chTop.setOption({
    animationDuration: 850,
    tooltip: { trigger: "axis", backgroundColor: c.tooltipBg, borderColor: c.tooltipBorder, textStyle: { color: c.text } },
    grid: { left: 170, right: 25, top: 18, bottom: 28 },
    xAxis: { type: "value", axisLabel: { color: c.muted, formatter: (v) => `${(v / 1e3).toFixed(0)}k` }, splitLine: { lineStyle: { color: c.grid } } },
    yAxis: { type: "category", data: topRev.map((x) => x.category_display), axisLabel: { color: c.text, fontSize: 11 } },
    series: [{
      name: "GMV",
      type: "bar",
      data: topRev.map((x) => x.total_gmv),
      itemStyle: { color: "#38bdf8", borderRadius: [0, 6, 6, 0] },
    }],
  });

  const frRev = [...high_freight_risk].reverse();
  const chFr = getChart("chart-prod-freight");
  chFr.setOption({
    animationDuration: 850,
    tooltip: { trigger: "axis", backgroundColor: c.tooltipBg, borderColor: c.tooltipBorder, textStyle: { color: c.text } },
    grid: { left: 170, right: 25, top: 18, bottom: 28 },
    xAxis: { type: "value", axisLabel: { color: c.muted, formatter: "{value}%" }, splitLine: { lineStyle: { color: c.grid } } },
    yAxis: { type: "category", data: frRev.map((x) => x.category_display), axisLabel: { color: c.text, fontSize: 11 } },
    series: [{
      name: "Freight Share %",
      type: "bar",
      data: frRev.map((x) => x.freight_share_pct),
      itemStyle: { color: "#fb7185", borderRadius: [0, 6, 6, 0] },
    }],
  });

  document.getElementById("table-prod-abc").innerHTML = `
    <table>
      <thead><tr><th>ABC Class</th><th>Categories</th><th>Units Sold</th><th>Total GMV</th><th>Avg Late %</th><th>Avg Review</th></tr></thead>
      <tbody>
        ${abc_summary.map((a) => `
          <tr>
            <td><span class="pill ${a.abc_class === "A" ? "good" : a.abc_class === "B" ? "warn" : "bad"}">Class ${a.abc_class}</span></td>
            <td>${a.categories}</td>
            <td>${fmtNumber(a.units_sold)}</td>
            <td>${fmtCurrency(a.total_gmv)}</td>
            <td>${a.avg_late_pct}%</td>
            <td>${a.avg_review}</td>
          </tr>
        `).join("")}
      </tbody>
    </table>
  `;
}

function renderPredictive() {
  const { forecast_metrics, forecast_series, late_delivery_model, daily_anomalies } = DATA.predictive;
  const c = themeColors();

  renderKpis("pred-kpis", [
    { label: "Late-Risk ROC-AUC", raw: late_delivery_model.roc_auc, format: (v) => v.toFixed(4), foot: `Out-of-time >= ${late_delivery_model.cutoff_date}`, tone: "good" },
    { label: "Classifier Recall", raw: late_delivery_model.recall * 100, format: (v) => `${v.toFixed(1)}%`, foot: `Precision: ${(late_delivery_model.precision * 100).toFixed(1)}%` },
    { label: "Forecast MAPE", raw: forecast_metrics.mape_pct, format: (v) => `${v.toFixed(2)}%`, foot: `MAE: ${fmtCurrency(forecast_metrics.mae)}`, tone: "good" },
    { label: "Anomalies Flagged", raw: daily_anomalies.length, format: (v) => fmtNumber(Math.round(v)), foot: "Top Isolation Forest days", tone: "warn" },
  ]);

  const chFc = getChart("chart-pred-forecast");
  chFc.setOption({
    animationDuration: 900,
    tooltip: { trigger: "axis", backgroundColor: c.tooltipBg, borderColor: c.tooltipBorder, textStyle: { color: c.text } },
    legend: { data: ["Actual GMV", "Model Forecast", "Upper CI", "Lower CI"], textStyle: { color: c.text } },
    grid: { left: 60, right: 25, top: 40, bottom: 30 },
    xAxis: { type: "category", data: forecast_series.map((r) => r.year_month), axisLabel: { color: c.muted } },
    yAxis: { type: "value", axisLabel: { color: c.muted, formatter: (v) => `${(v / 1e3).toFixed(0)}k` }, splitLine: { lineStyle: { color: c.grid } } },
    series: [
      { name: "Actual GMV", type: "line", smooth: true, data: forecast_series.map((r) => r.actual), lineStyle: { width: 3, color: "#38bdf8" }, itemStyle: { color: "#38bdf8" } },
      { name: "Model Forecast", type: "line", smooth: true, data: forecast_series.map((r) => r.forecast), lineStyle: { width: 2.5, type: "dashed", color: "#34d399" }, itemStyle: { color: "#34d399" } },
      { name: "Upper CI", type: "line", smooth: true, data: forecast_series.map((r) => r.upper_ci), lineStyle: { width: 1, type: "dotted", color: "#94a3b8" }, symbol: "none" },
      { name: "Lower CI", type: "line", smooth: true, data: forecast_series.map((r) => r.lower_ci), lineStyle: { width: 1, type: "dotted", color: "#94a3b8" }, symbol: "none" },
    ],
  });

  const feats = [...late_delivery_model.top_features].reverse();
  const chFeat = getChart("chart-pred-features");
  chFeat.setOption({
    animationDuration: 850,
    tooltip: { trigger: "axis", backgroundColor: c.tooltipBg, borderColor: c.tooltipBorder, textStyle: { color: c.text } },
    grid: { left: 165, right: 20, top: 18, bottom: 28 },
    xAxis: { type: "value", axisLabel: { color: c.muted }, splitLine: { lineStyle: { color: c.grid } } },
    yAxis: { type: "category", data: feats.map((f) => f.feature), axisLabel: { color: c.text, fontSize: 11 } },
    series: [{
      type: "bar",
      data: feats.map((f) => f.importance),
      itemStyle: { color: "#818cf8", borderRadius: [0, 6, 6, 0] },
    }],
  });

  const cm = late_delivery_model.confusion_matrix;
  document.getElementById("pred-confusion").innerHTML = `
    <div class="cm-cell"><span>True On-Time (TN)</span><strong style="color:var(--success)">${fmtNumber(cm[0][0])}</strong></div>
    <div class="cm-cell"><span>False Late Alert (FP)</span><strong style="color:var(--warning)">${fmtNumber(cm[0][1])}</strong></div>
    <div class="cm-cell"><span>Missed Late (FN)</span><strong style="color:var(--danger)">${fmtNumber(cm[1][0])}</strong></div>
    <div class="cm-cell"><span>True Late Caught (TP)</span><strong style="color:var(--primary)">${fmtNumber(cm[1][1])}</strong></div>
  `;

  document.getElementById("table-pred-anomalies").innerHTML = `
    <table>
      <thead><tr><th>Date</th><th>Orders</th><th>Revenue</th></tr></thead>
      <tbody>
        ${daily_anomalies.map((a) => `
          <tr>
            <td><strong>${a.order_date}</strong></td>
            <td>${fmtNumber(a.orders)}</td>
            <td>${fmtCurrency(a.revenue)}</td>
          </tr>
        `).join("")}
      </tbody>
    </table>
  `;
}

function updateSimulator() {
  const b = DATA.decision.baseline;
  const disc = Number(document.getElementById("sim-discount").value);
  const slaCut = Number(document.getElementById("sim-sla").value);
  const mktShift = Number(document.getElementById("sim-mkt").value);

  document.getElementById("val-discount").textContent = `${disc}%`;
  document.getElementById("val-sla").textContent = `${slaCut}%`;
  document.getElementById("val-mkt").textContent = `${mktShift}%`;

  const volumeLift = 1 + (disc * 0.014);
  const netPriceFactor = 1 - (disc * 0.01);
  const simGmv = b.baseline_gmv * volumeLift * netPriceFactor;
  const gmvDelta = simGmv - b.baseline_gmv;

  const newLatePct = b.baseline_late_pct * (1 - slaCut / 100);
  const reviewGap = b.on_time_avg_review - b.late_avg_review;
  const reviewLift = (b.baseline_late_pct - newLatePct) / 100 * reviewGap;

  const extraDeals = Math.round(b.mql_closed * (mktShift * 0.012));

  document.getElementById("sim-results").innerHTML = `
    <div class="sim-metric">
      <span>Projected GMV</span>
      <strong>${fmtCurrency(simGmv)}</strong>
      <small>${gmvDelta >= 0 ? "+" : ""}${fmtCurrency(gmvDelta)} vs baseline</small>
    </div>
    <div class="sim-metric">
      <span>Projected Late Rate</span>
      <strong>${newLatePct.toFixed(2)}%</strong>
      <small>Down from ${b.baseline_late_pct}% baseline</small>
    </div>
    <div class="sim-metric">
      <span>Estimated Review Lift</span>
      <strong>+${reviewLift.toFixed(3)} ★</strong>
      <small>On-time (${b.on_time_avg_review}) vs Late (${b.late_avg_review})</small>
    </div>
    <div class="sim-metric">
      <span>Incremental Closed Sellers</span>
      <strong>+${fmtNumber(extraDeals)} deals</strong>
      <small>From ${fmtNumber(b.mql_closed)} baseline closed MQLs</small>
    </div>
  `;
}

function renderDecision() {
  const { funnel_by_origin, recommendations } = DATA.decision;
  const c = themeColors();

  updateSimulator();

  const chFun = getChart("chart-dec-funnel");
  chFun.setOption({
    animationDuration: 850,
    tooltip: { trigger: "axis", backgroundColor: c.tooltipBg, borderColor: c.tooltipBorder, textStyle: { color: c.text } },
    legend: { data: ["MQLs", "Conversion %"], textStyle: { color: c.text } },
    grid: { left: 55, right: 50, top: 38, bottom: 52 },
    xAxis: { type: "category", data: funnel_by_origin.map((f) => f.origin), axisLabel: { color: c.muted, rotate: 22 } },
    yAxis: [
      { type: "value", axisLabel: { color: c.muted }, splitLine: { lineStyle: { color: c.grid } } },
      { type: "value", axisLabel: { color: c.muted, formatter: "{value}%" }, splitLine: { show: false } },
    ],
    series: [
      { name: "MQLs", type: "bar", data: funnel_by_origin.map((f) => f.mqls), itemStyle: { color: "#38bdf8", borderRadius: [6, 6, 0, 0] } },
      { name: "Conversion %", type: "line", yAxisIndex: 1, smooth: true, data: funnel_by_origin.map((f) => f.conversion_pct), lineStyle: { width: 3, color: "#34d399" }, itemStyle: { color: "#34d399" } },
    ],
  });

  document.getElementById("dec-recommendations").innerHTML = recommendations.map((r) => `
    <div class="rec-item">
      <div class="rec-top">
        <strong>${r.title}</strong>
        <span class="pill good">${r.module}</span>
      </div>
      <div class="rec-impact">${r.impact}</div>
      <p>${r.action}</p>
    </div>
  `).join("");
}

function renderOperations() {
  const { sla_summary, status_distribution, top_sellers, at_risk_sellers, sentiment_breakdown } = DATA.operations;
  const c = themeColors();

  renderKpis("ops-kpis", [
    { label: "On-Time Delivery", raw: sla_summary.on_time_rate_pct, format: (v) => `${v.toFixed(2)}%`, foot: "Delivered <= estimated date", tone: "good" },
    { label: "Median Delivery", raw: sla_summary.median_delivery_days, format: (v) => `${v.toFixed(1)} days`, foot: `Estimated: ${sla_summary.median_estimated_days} days` },
    { label: "Carrier Handover", raw: sla_summary.median_carrier_handover_hours, format: (v) => `${v.toFixed(1)} hrs`, foot: `Approval: ${sla_summary.median_approval_hours} hrs` },
    { label: "Date Anomalies", raw: sla_summary.date_anomalies_flagged, format: (v) => fmtNumber(Math.round(v)), foot: "Flagged in data audit", tone: "warn" },
  ]);

  const chStat = getChart("chart-ops-status");
  chStat.setOption({
    animationDuration: 800,
    tooltip: { trigger: "axis", backgroundColor: c.tooltipBg, borderColor: c.tooltipBorder, textStyle: { color: c.text } },
    grid: { left: 100, right: 25, top: 16, bottom: 28 },
    xAxis: { type: "value", axisLabel: { color: c.muted }, splitLine: { lineStyle: { color: c.grid } } },
    yAxis: { type: "category", data: [...status_distribution].reverse().map((s) => s.order_status), axisLabel: { color: c.text } },
    series: [{ type: "bar", data: [...status_distribution].reverse().map((s) => s.orders), itemStyle: { color: "#38bdf8", borderRadius: [0, 6, 6, 0] } }],
  });

  const chSent = getChart("chart-ops-sentiment");
  chSent.setOption({
    animationDuration: 800,
    tooltip: { trigger: "item", formatter: "{b}: {c} ({d}%)", backgroundColor: c.tooltipBg, borderColor: c.tooltipBorder, textStyle: { color: c.text } },
    legend: { bottom: 0, textStyle: { color: c.text } },
    series: [{
      type: "pie",
      radius: ["45%", "72%"],
      center: ["50%", "44%"],
      data: sentiment_breakdown.map((s) => ({ name: s.sentiment_bucket, value: s.count })),
      color: ["#34d399", "#fbbf24", "#fb7185"],
    }],
  });

  const sellerTable = (rows) => `
    <table>
      <thead><tr><th>Seller</th><th>State</th><th>Orders</th><th>GMV</th><th>Late %</th><th>Review</th></tr></thead>
      <tbody>
        ${rows.map((s) => `
          <tr>
            <td><code>${s.seller_id.slice(0, 10)}…</code></td>
            <td>${s.seller_state}</td>
            <td>${fmtNumber(s.orders)}</td>
            <td>${fmtCurrency(s.total_gmv)}</td>
            <td><span class="pill ${s.late_pct > 15 ? "bad" : s.late_pct > 8 ? "warn" : "good"}">${s.late_pct}%</span></td>
            <td>${s.avg_review}</td>
          </tr>
        `).join("")}
      </tbody>
    </table>
  `;
  document.getElementById("table-ops-top-sellers").innerHTML = sellerTable(top_sellers);
  document.getElementById("table-ops-risk-sellers").innerHTML = sellerTable(at_risk_sellers);
}

function renderActiveModule(mod) {
  document.getElementById("moduleTitle").textContent = MODULE_META[mod].title;
  document.getElementById("moduleSubtitle").textContent = MODULE_META[mod].subtitle;

  document.querySelectorAll(".nav-item").forEach((b) => b.classList.toggle("active", b.dataset.module === mod));
  document.querySelectorAll(".module-view").forEach((v) => v.classList.toggle("active", v.id === `mod-${mod}`));

  if (mod === "executive") renderExecutive();
  if (mod === "customer") renderCustomer();
  if (mod === "product") renderProduct();
  if (mod === "predictive") renderPredictive();
  if (mod === "decision") renderDecision();
  if (mod === "operations") renderOperations();
}

async function init() {
  if (window.NEXUS_DATA) {
    DATA = window.NEXUS_DATA;
  } else {
    const res = await fetch("dashboard_data.json");
    DATA = await res.json();
  }

  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.addEventListener("click", () => {
      renderActiveModule(btn.dataset.module);
      document.getElementById("sidebar").classList.remove("open");
      document.getElementById("sidebarBackdrop").classList.remove("open");
    });
  });

  ["sim-discount", "sim-sla", "sim-mkt"].forEach((id) => {
    document.getElementById(id).addEventListener("input", updateSimulator);
  });

  const menuToggle = document.getElementById("menuToggle");
  const sidebar = document.getElementById("sidebar");
  const backdrop = document.getElementById("sidebarBackdrop");
  menuToggle.addEventListener("click", () => {
    sidebar.classList.toggle("open");
    backdrop.classList.toggle("open");
  });
  backdrop.addEventListener("click", () => {
    sidebar.classList.remove("open");
    backdrop.classList.remove("open");
  });

  document.getElementById("themeToggle").addEventListener("click", () => {
    const html = document.documentElement;
    const next = html.getAttribute("data-theme") === "dark" ? "light" : "dark";
    html.setAttribute("data-theme", next);
    document.getElementById("themeIcon").textContent = next === "dark" ? "☀️" : "🌙";
    document.getElementById("themeText").textContent = next === "dark" ? "Light Mode" : "Dark Mode";
    const activeBtn = document.querySelector(".nav-item.active");
    renderActiveModule(activeBtn.dataset.module);
  });

  window.addEventListener("resize", () => {
    Object.values(chartInstances).forEach((ch) => ch && ch.resize());
  });

  renderActiveModule("executive");
}

init().catch((err) => {
  console.error("Failed to load NEXUS dashboard data:", err);
});
