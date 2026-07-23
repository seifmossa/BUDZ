/* ==========================================================================
   BUDZ Customer PWA — router + screens (vanilla JS).
   Skeleton scope: dayparted home, live menu, fast customization, cart,
   mock checkout, live order status, OTP account, loyalty wallet.
   Deferred (designed in docs): subscription pass, tiers, referrals engine,
   personalized offers, content feed, full AR copy.
   ========================================================================== */
const BUDZ = (() => {
  const state = {
    route: "home",
    locale: localStorage.getItem("budz_locale") || "en",
    menu: null,
    daypart: null,
    cart: [],            // [{item, options:[], lineTotal}]
    user: null,
    activeOrderId: null,
    statusTimer: null,
  };

  // --- Minimal i18n scaffold (extend with full AR copy at buildout) ---
  const STR = {
    en: { good_am: "Good morning ☀️", good_pm: "Good evening 🌙",
          am_line: "Your coffee is one tap away.", pm_line: "Pizza o'clock in Maadi.",
          your_usual: "Your usual", browse: "Browse the menu", menu: "Menu",
          add: "Add", checkout: "Checkout", pay: "Place order", total: "Total",
          points: "pts", login: "Log in", signout: "Sign out" },
    ar: { good_am: "صباح الخير ☀️", good_pm: "مساء الخير 🌙",
          am_line: "قهوتك على بعد ضغطة واحدة.", pm_line: "معاد البيتزا في المعادي.",
          your_usual: "المعتاد", browse: "تصفح المنيو", menu: "المنيو",
          add: "أضف", checkout: "الدفع", pay: "أكد الطلب", total: "الإجمالي",
          points: "نقطة", login: "تسجيل الدخول", signout: "خروج" },
  };
  const t = (k) => (STR[state.locale] && STR[state.locale][k]) || STR.en[k] || k;

  const app = () => document.getElementById("app");
  const money = (n) => "EGP " + Math.round(n);

  function toast(msg) {
    const el = document.getElementById("toast");
    el.textContent = msg; el.classList.add("show");
    setTimeout(() => el.classList.remove("show"), 1800);
  }

  // --------------------------------------------------------------- boot
  async function init() {
    applyLocale();
    try {
      const t0 = API.getToken();
      if (t0) { /* token present; wallet fetch confirms session */ }
    } catch (e) {}
    await loadMenu();
    go(state.route);
  }

  function applyLocale() {
    document.body.setAttribute("dir", state.locale === "ar" ? "rtl" : "ltr");
    document.documentElement.lang = state.locale;
  }

  function toggleLocale() {
    state.locale = state.locale === "en" ? "ar" : "en";
    localStorage.setItem("budz_locale", state.locale);
    applyLocale();
    go(state.route);
  }

  async function loadMenu() {
    try {
      state.menu = await API.menu();
      state.daypart = state.menu.daypart;
    } catch (e) {
      state.menu = { categories: [], all_categories: [] };
    }
  }

  // --------------------------------------------------------------- routing
  function go(route) {
    state.route = route;
    document.querySelectorAll(".navbtn").forEach((b) =>
      b.classList.toggle("active", b.dataset.nav === route));
    ({ home: renderHome, menu: renderMenu, orders: renderOrders, account: renderAccount }[route] || renderHome)();
    window.scrollTo(0, 0);
  }

  function topbar() {
    const pts = state.user ? state.user.points_balance : 0;
    return `
      <div class="topbar">
        <div class="wordmark">BU<span>DZ</span></div>
        <div style="display:flex;gap:8px">
          <button class="pill" onclick="BUDZ.toggleLocale()">${state.locale === "en" ? "ع" : "EN"}</button>
          <button class="pill points" onclick="BUDZ.go('account')">⭐ ${pts} ${t("points")}</button>
        </div>
      </div>`;
  }

  // --------------------------------------------------------------- HOME
  function renderHome() {
    const isAM = (state.daypart || "am") === "am";
    const cats = (state.menu.all_categories || []);
    // "Your usual": bestsellers as a stand-in until order history personalizes.
    const usual = [];
    cats.forEach((c) => c.items.forEach((i) => { if ((i.tags || []).includes("bestseller")) usual.push(i); }));

    // Lead with the right engine: AM = coffee/breakfast first, PM = pizza first.
    let featured;
    if (isAM) {
      featured = cats.filter((c) => c.daypart.includes("am"));
    } else {
      const pm = cats.filter((c) => c.daypart.includes("pm"));
      const allDay = cats.filter((c) => c.daypart.includes("all") && !c.daypart.includes("pm"));
      featured = [...pm, ...allDay];
    }

    app().innerHTML = topbar() + `
      <div class="daypart-hero">
        <h1>${isAM ? t("good_am") : t("good_pm")}</h1>
        <p>${isAM ? t("am_line") : t("pm_line")}</p>
      </div>

      <div class="section">
        <div class="section-head"><h2>${t("your_usual")}</h2><a onclick="BUDZ.go('orders')">History →</a></div>
        <div class="hscroll">
          ${usual.slice(0, 6).map((i) => `
            <div class="usual-card" onclick="BUDZ.openItem('${i.id}')">
              <div class="emoji">${i.image || "🥤"}</div>
              <div class="name">${localName(i)}</div>
              <div class="sub">${money(i.price)}</div>
              <button class="reorder" onclick="event.stopPropagation();BUDZ.quickAdd('${i.id}')">↺ ${t("add")}</button>
            </div>`).join("") || `<div class="empty">Sign in to see your usual</div>`}
        </div>
      </div>

      <div class="section">
        <div class="section-head"><h2>${isAM ? "This morning" : "Tonight"}</h2><a onclick="BUDZ.go('menu')">${t("browse")} →</a></div>
        ${featured.slice(0, 2).map(renderCategoryBlock).join("")}
      </div>`;
    updateCartFab();
  }

  function renderCategoryBlock(cat) {
    return `
      <h3 style="margin:8px 0 12px;font-size:15px;color:var(--ink-soft)">${localCat(cat)}</h3>
      <div class="menu-list" style="padding:0;margin-bottom:16px">
        ${cat.items.slice(0, 4).map(menuCard).join("")}
      </div>`;
  }

  // --------------------------------------------------------------- MENU
  function renderMenu() {
    const cats = state.menu.all_categories || [];
    if (!state._activeTab) state._activeTab = cats[0] && cats[0].category;
    const active = cats.find((c) => c.category === state._activeTab) || cats[0];

    app().innerHTML = topbar() + `
      <div class="section-head" style="padding:0 16px"><h2>${t("menu")}</h2></div>
      <div class="tabs">
        ${cats.map((c) => `<div class="tab ${c.category === state._activeTab ? "active" : ""}" onclick="BUDZ.setTab('${c.category}')">${localCat(c)}</div>`).join("")}
      </div>
      <div class="menu-list">
        ${(active ? active.items : []).map(menuCard).join("")}
      </div>`;
    updateCartFab();
  }

  function setTab(cat) { state._activeTab = cat; renderMenu(); }

  function menuCard(i) {
    const so = i.available === false;
    return `
      <div class="menu-item ${so ? "soldout" : ""}" onclick="${so ? "" : `BUDZ.openItem('${i.id}')`}">
        ${(i.tags && i.tags[0]) ? `<span class="tag">${i.tags[0]}</span>` : ""}
        <div class="emoji">${i.image || "🥤"}</div>
        <div class="name">${localName(i)}</div>
        <div class="name-ar">${state.locale === "en" ? (i.name_ar || "") : (i.name_en || "")}</div>
        <div class="price">${money(i.price)}</div>
        ${so ? `<div class="tag" style="margin-top:6px">Sold out</div>` : `<button class="add" onclick="event.stopPropagation();BUDZ.openItem('${i.id}')">+</button>`}
      </div>`;
  }

  // ----------------------------------------------------- item customization
  function findItem(id) {
    for (const c of (state.menu.all_categories || []))
      for (const i of c.items) if (i.id === id) return i;
    return null;
  }

  function openItem(id) {
    const item = findItem(id);
    if (!item) return;
    const sel = {}; // {modIndex: [optNames]}
    renderItemSheet(item, sel);
  }

  function quickAdd(id) {
    const item = findItem(id);
    if (!item) return;
    addToCart(item, [], item.price);
    toast(localName(item) + " added");
  }

  function renderItemSheet(item, sel) {
    const mods = item.modifiers || [];
    const extra = () => Object.values(sel).flat().reduce((s, o) => s + o.price, 0);
    const html = `
      <div style="text-align:center;font-size:56px">${item.image || "🥤"}</div>
      <h3 style="text-align:center">${localName(item)}</h3>
      <p style="text-align:center;color:var(--text-muted);margin-bottom:12px">${money(item.price)}</p>
      ${mods.map((m, mi) => `
        <div style="margin:14px 0">
          <div style="font-weight:700;margin-bottom:8px">${m.name_en}${m.type === "single" ? "" : " (optional)"}</div>
          <div class="chip-select">
            ${m.options.map((o, oi) => `
              <div class="chip" data-mi="${mi}" data-oi="${oi}"
                   onclick="BUDZ.pickOption(${mi},${oi},'${m.type}')">
                ${o.name_en}${o.price ? " +" + o.price : ""}
              </div>`).join("")}
          </div>
        </div>`).join("")}
      <button class="btn" onclick="BUDZ.confirmItem('${item.id}')">
        ${t("add")} · <span id="sheetTotal">${money(item.price)}</span>
      </button>`;
    openSheet(html);
    // stash for handlers
    state._sheetItem = item;
    state._sheetSel = sel;
  }

  function pickOption(mi, oi, type) {
    const item = state._sheetItem, sel = state._sheetSel;
    const mod = item.modifiers[mi];
    const opt = mod.options[oi];
    if (type === "single") {
      sel[mi] = [opt];
      document.querySelectorAll(`.chip[data-mi="${mi}"]`).forEach((c) =>
        c.classList.toggle("on", +c.dataset.oi === oi));
    } else {
      sel[mi] = sel[mi] || [];
      const idx = sel[mi].findIndex((o) => o.name_en === opt.name_en);
      const chip = document.querySelector(`.chip[data-mi="${mi}"][data-oi="${oi}"]`);
      if (idx >= 0) { sel[mi].splice(idx, 1); chip.classList.remove("on"); }
      else { sel[mi].push(opt); chip.classList.add("on"); }
    }
    const extra = Object.values(sel).flat().reduce((s, o) => s + o.price, 0);
    document.getElementById("sheetTotal").textContent = money(item.price + extra);
  }

  function confirmItem(id) {
    const item = state._sheetItem, sel = state._sheetSel;
    const opts = Object.values(sel).flat();
    const line = item.price + opts.reduce((s, o) => s + o.price, 0);
    addToCart(item, opts, line);
    closeSheet();
    toast(localName(item) + " added");
  }

  // --------------------------------------------------------------- CART
  function addToCart(item, options, lineTotal) {
    state.cart.push({ id: item.id, name: localName(item), options, lineTotal });
    updateCartFab();
  }

  function cartTotal() { return state.cart.reduce((s, l) => s + l.lineTotal, 0); }

  function updateCartFab() {
    const fab = document.getElementById("cartFab");
    if (!state.cart.length) { fab.classList.remove("show"); return; }
    fab.classList.add("show");
    document.getElementById("cartCount").textContent = state.cart.length + " items";
    document.getElementById("cartTotal").textContent = money(cartTotal());
  }

  function openCart() {
    if (!state.cart.length) return;
    const html = `
      <h3>Your order</h3>
      ${state.cart.map((l, i) => `
        <div class="cart-line">
          <span>${l.name}${l.options.length ? " · " + l.options.map((o) => o.name_en).join(", ") : ""}</span>
          <span>${money(l.lineTotal)} <a onclick="BUDZ.removeLine(${i})" style="color:var(--coral);cursor:pointer">✕</a></span>
        </div>`).join("")}
      <div class="cart-line" style="font-weight:800;border:none">
        <span>${t("total")}</span><span>${money(cartTotal())}</span>
      </div>
      <button class="btn" onclick="BUDZ.checkout()">${t("checkout")}</button>`;
    openSheet(html);
  }

  function removeLine(i) { state.cart.splice(i, 1); updateCartFab(); state.cart.length ? openCart() : closeSheet(); }

  // --------------------------------------------------------------- CHECKOUT
  function checkout() {
    if (!state.user) { closeSheet(); toast("Please sign in first"); go("account"); return; }
    let fulfilment = "pickup", method = "card";
    const html = `
      <h3>${t("checkout")}</h3>
      <div style="margin:12px 0"><div style="font-weight:700;margin-bottom:8px">Fulfilment</div>
        <div class="chip-select" id="ful">
          <div class="chip on" onclick="BUDZ.pickFul(this,'pickup')">🏃 Pickup</div>
          <div class="chip" onclick="BUDZ.pickFul(this,'delivery')">🛵 Delivery</div>
        </div></div>
      <div style="margin:12px 0"><div style="font-weight:700;margin-bottom:8px">Payment</div>
        <div class="chip-select" id="pay">
          <div class="chip on" onclick="BUDZ.pickPay(this,'card')">💳 Card</div>
          <div class="chip" onclick="BUDZ.pickPay(this,'wallet')">📱 Wallet</div>
          <div class="chip" onclick="BUDZ.pickPay(this,'instapay')">⚡ InstaPay</div>
          <div class="chip" onclick="BUDZ.pickPay(this,'cash')">💵 Cash</div>
        </div></div>
      <div class="cart-line" style="font-weight:800;border:none">
        <span>${t("total")}</span><span>${money(cartTotal())}</span>
      </div>
      <button class="btn" onclick="BUDZ.placeOrder()">${t("pay")} · ${money(cartTotal())}</button>`;
    openSheet(html);
    state._checkout = { fulfilment, method };
  }

  function pickFul(el, v) { document.querySelectorAll("#ful .chip").forEach((c) => c.classList.remove("on")); el.classList.add("on"); state._checkout.fulfilment = v; }
  function pickPay(el, v) { document.querySelectorAll("#pay .chip").forEach((c) => c.classList.remove("on")); el.classList.add("on"); state._checkout.method = v; }

  async function placeOrder() {
    try {
      const res = await API.createOrder({
        items: state.cart.map((l) => ({ id: l.id, options: l.options })),
        total: cartTotal(),
        fulfilment: state._checkout.fulfilment,
        payment_method: state._checkout.method,
      });
      state.user.points_balance = res.points_balance;
      state.cart = []; updateCartFab();
      state.activeOrderId = res.foodics_order_id;
      closeSheet();
      toast(`Order placed! +${res.points_earned} pts`);
      go("orders");
    } catch (e) {
      toast(e.error || "Order failed");
    }
  }

  // --------------------------------------------------------------- ORDERS / STATUS
  async function renderOrders() {
    app().innerHTML = topbar() + `<div class="section"><div class="section-head"><h2>Orders</h2></div><div id="ordersBody"><div class="empty">Loading…</div></div></div>`;
    const body = document.getElementById("ordersBody");

    if (state.activeOrderId) {
      pollStatus(state.activeOrderId, body);
    }
    if (!state.user) { body.innerHTML = `<div class="empty">Sign in to see your orders</div>`; return; }
    try {
      const hist = await API.history();
      const histHtml = hist.length ? hist.map((h) => `
        <div class="cart-line">
          <span>${h.foodics_order_id} · ${h.daypart.toUpperCase()} · ${h.fulfilment}</span>
          <span>${money(h.total)}</span>
        </div>`).join("") : `<div class="empty">No orders yet</div>`;
      if (!state.activeOrderId) body.innerHTML = histHtml;
      else body.insertAdjacentHTML("beforeend", `<h3 style="margin:20px 0 8px">History</h3>` + histHtml);
    } catch (e) {
      if (!state.activeOrderId) body.innerHTML = `<div class="empty">Sign in to see your orders</div>`;
    }
  }

  async function pollStatus(id, container) {
    const steps = [["received", "📥"], ["making", "👨‍🍳"], ["ready", "✅"], ["completed", "🎉"]];
    async function tick() {
      let s;
      try { s = (await API.orderStatus(id)).status; } catch (e) { s = "received"; }
      const idx = steps.findIndex((x) => x[0] === s);
      container.querySelector("#track")?.remove();
      const track = `
        <div id="track">
          <h3 style="margin-bottom:6px">Order ${id}</h3>
          <div class="status-track">
            ${steps.map((st, i) => `
              <div class="status-step ${i < idx ? "done" : i === idx ? "active" : ""}">
                <div class="dot">${st[1]}</div>${st[0]}
              </div>`).join("")}
          </div>
        </div>`;
      container.insertAdjacentHTML("afterbegin", track);
      if (s !== "completed") { clearTimeout(state.statusTimer); state.statusTimer = setTimeout(tick, 5000); }
    }
    tick();
  }

  // --------------------------------------------------------------- ACCOUNT
  function renderAccount() {
    if (state.user) return renderProfile();
    app().innerHTML = topbar() + `
      <div class="section">
        <div class="section-head"><h2>${t("login")}</h2></div>
        <p style="color:var(--text-muted);margin-bottom:16px">Sign in with your phone to save favorites, earn points, and reorder in seconds.</p>
        <input id="phone" placeholder="01xxxxxxxxx" style="width:100%;padding:16px;border-radius:var(--r-md);border:1px solid var(--line);font-size:16px" />
        <button class="btn" onclick="BUDZ.requestOtp()">Send code</button>
        <div id="otpBox"></div>
      </div>`;
  }

  async function requestOtp() {
    const phone = document.getElementById("phone").value.trim();
    if (!phone) return toast("Enter your phone");
    try {
      const r = await API.requestOtp(phone);
      state._phone = phone;
      document.getElementById("otpBox").innerHTML = `
        <input id="otp" placeholder="6-digit code" style="width:100%;padding:16px;border-radius:var(--r-md);border:1px solid var(--line);font-size:16px;margin-top:12px" />
        <button class="btn" onclick="BUDZ.verifyOtp()">Verify</button>
        ${r.dev_otp ? `<p style="text-align:center;color:var(--text-muted);margin-top:8px">Dev code: <b>${r.dev_otp}</b></p>` : ""}`;
    } catch (e) { toast(e.error || "Failed to send code"); }
  }

  async function verifyOtp() {
    const code = document.getElementById("otp").value.trim();
    try {
      const r = await API.verifyOtp(state._phone, code);
      API.setToken(r.token);
      state.user = r.user;
      toast(r.new_user ? "Welcome to BUDZ! 🎉" : "Welcome back!");
      go("home");
    } catch (e) { toast(e.error || "Invalid code"); }
  }

  function renderProfile() {
    const u = state.user;
    const tierLabel = { bud: "🌱 Bud", regular: "☕ Regular", vip: "👑 VIP" }[u.tier] || u.tier;
    app().innerHTML = topbar() + `
      <div class="section">
        <div class="daypart-hero" style="background:linear-gradient(135deg,var(--ink),#3a3330)">
          <h1>${u.name || u.phone}</h1>
          <p>${tierLabel} · ⭐ ${u.points_balance} ${t("points")}</p>
        </div>
        <div class="section-head"><h2>Rewards</h2></div>
        <div class="usual-card" style="min-width:auto">
          <div class="name">Referral code</div>
          <div class="sub" style="font-size:16px;font-weight:800;color:var(--coral)">${u.referral_code}</div>
          <p style="font-size:12px;color:var(--text-muted);margin-top:6px">Share it — you both earn when a friend orders.</p>
        </div>
        <div style="margin-top:16px;padding:16px;background:var(--surface-2);border-radius:var(--r-md);border:1px dashed var(--coral-soft)">
          <b>☕ BUDZ Coffee Pass</b>
          <p style="font-size:13px;color:var(--text-muted);margin-top:4px">Coming soon — a fixed monthly fee for your daily coffee. (Phase 2)</p>
        </div>
        <button class="btn ghost" onclick="BUDZ.signout()">${t("signout")}</button>
      </div>`;
  }

  function signout() { API.clearToken(); state.user = null; go("home"); }

  // --------------------------------------------------------------- sheet utils
  function openSheet(html) {
    const s = document.getElementById("sheet");
    s.innerHTML = html; s.style.display = "block";
    document.getElementById("backdrop").classList.add("open");
  }
  function closeSheet() {
    document.getElementById("sheet").style.display = "none";
    document.getElementById("backdrop").classList.remove("open");
  }

  // --------------------------------------------------------------- helpers
  function localName(i) { return state.locale === "ar" ? (i.name_ar || i.name_en) : i.name_en; }
  function localCat(c) { return state.locale === "ar" ? (c.category_ar || c.category) : c.category; }

  // public API
  return { init, go, toggleLocale, openItem, quickAdd, pickOption, confirmItem,
           openCart, removeLine, checkout, pickFul, pickPay, placeOrder,
           setTab, requestOtp, verifyOtp, signout, closeSheet };
})();

document.addEventListener("DOMContentLoaded", BUDZ.init);
