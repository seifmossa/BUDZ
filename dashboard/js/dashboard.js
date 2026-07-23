/* BUDZ Owner Dashboard — pulls /api/dashboard and renders Chart.js views. */
const CORAL = "#E86A4F";
const INK = "#1B1B1B";
const CREAM_DEEP = "#F2DCD2";
const PALETTE = [CORAL, INK, "#F4A08C", "#8A7F7A", "#2E9E6B"];

const KPI_CARDS = [
  { key: "owned_channel_share_pct", label: "Owned-channel order share", suffix: "%", coral: true, hint: "app vs Talabat/elmenus" },
  { key: "orders_per_user", label: "Orders / user", suffix: "", hint: "frequency" },
  { key: "avg_ticket_egp", label: "Avg ticket", prefix: "EGP ", hint: "across channels" },
  { key: "am_pm_cross_rate_pct", label: "AM→PM cross rate", suffix: "%", coral: true, hint: "coffee buyers who also buy pizza" },
  { key: "redemption_rate_pct", label: "Loyalty redemption", suffix: "%", hint: "orders using points" },
  { key: "active_subscriptions", label: "Active Passes", suffix: "", hint: "Coffee/Matcha subscribers" },
  { key: "revenue_egp", label: "Revenue (period)", prefix: "EGP ", hint: "all channels" },
  { key: "total_users", label: "App users", suffix: "", hint: "registered" },
];

async function load() {
  let data;
  try {
    const res = await fetch("/api/dashboard");
    data = await res.json();
  } catch (e) {
    document.getElementById("kpis").innerHTML = "<p>Could not load metrics. Is the API running?</p>";
    return;
  }
  renderKpis(data.kpis);
  renderChannel(data.channel_mix);
  renderRevenue(data.channel_mix);
  renderDaypart(data.daypart_mix);
  renderTargets(data.kpis);
}

function fmt(v) { return typeof v === "number" ? v.toLocaleString() : v; }

function renderKpis(k) {
  document.getElementById("kpis").innerHTML = KPI_CARDS.map((c) => `
    <div class="kpi">
      <div class="label">${c.label}</div>
      <div class="value ${c.coral ? "coral" : ""}">${c.prefix || ""}${fmt(k[c.key])}${c.suffix || ""}</div>
      <div class="hint">${c.hint}</div>
    </div>`).join("");
}

function renderChannel(mix) {
  new Chart(document.getElementById("channelChart"), {
    type: "doughnut",
    data: {
      labels: mix.map((m) => m.channel),
      datasets: [{ data: mix.map((m) => m.count), backgroundColor: PALETTE, borderWidth: 0 }],
    },
    options: { plugins: { legend: { position: "bottom" } }, cutout: "62%" },
  });
}

function renderRevenue(mix) {
  new Chart(document.getElementById("revChart"), {
    type: "bar",
    data: {
      labels: mix.map((m) => m.channel),
      datasets: [{ label: "EGP", data: mix.map((m) => m.revenue), backgroundColor: CORAL, borderRadius: 8 }],
    },
    options: { plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true } } },
  });
}

function renderDaypart(mix) {
  new Chart(document.getElementById("daypartChart"), {
    type: "bar",
    data: {
      labels: mix.map((m) => m.daypart.toUpperCase()),
      datasets: [{ label: "orders", data: mix.map((m) => m.count), backgroundColor: [CORAL, INK, CREAM_DEEP], borderRadius: 8 }],
    },
    options: { plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true } } },
  });
}

function renderTargets(k) {
  // Illustrative Phase-1 targets vs current (see docs/03).
  const rows = [
    ["Owned share %", k.owned_channel_share_pct, 60],
    ["Cross rate %", k.am_pm_cross_rate_pct, 25],
    ["Redemption %", k.redemption_rate_pct, 30],
  ];
  new Chart(document.getElementById("targetChart"), {
    type: "bar",
    data: {
      labels: rows.map((r) => r[0]),
      datasets: [
        { label: "Actual", data: rows.map((r) => r[1]), backgroundColor: CORAL, borderRadius: 8 },
        { label: "Target", data: rows.map((r) => r[2]), backgroundColor: INK, borderRadius: 8 },
      ],
    },
    options: { plugins: { legend: { position: "bottom" } }, scales: { y: { beginAtZero: true } } },
  });
}

load();
