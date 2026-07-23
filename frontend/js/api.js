/* Thin fetch wrapper around the BUDZ experience-layer API. */
const API = (() => {
  const base = "/api";
  let token = localStorage.getItem("budz_token") || null;

  function headers() {
    const h = { "Content-Type": "application/json" };
    if (token) h["Authorization"] = "Bearer " + token;
    return h;
  }

  async function req(path, opts = {}) {
    const res = await fetch(base + path, { headers: headers(), ...opts });
    if (!res.ok) throw await res.json().catch(() => ({ error: res.statusText }));
    return res.json();
  }

  return {
    setToken(t) { token = t; localStorage.setItem("budz_token", t); },
    getToken() { return token; },
    clearToken() { token = null; localStorage.removeItem("budz_token"); },
    health: () => req("/health"),
    menu: (daypart) => req("/menu" + (daypart ? "?daypart=" + daypart : "")),
    requestOtp: (phone) => req("/auth/request-otp", { method: "POST", body: JSON.stringify({ phone }) }),
    verifyOtp: (phone, code) => req("/auth/verify-otp", { method: "POST", body: JSON.stringify({ phone, code }) }),
    wallet: () => req("/loyalty/wallet"),
    createOrder: (payload) => req("/orders", { method: "POST", body: JSON.stringify(payload) }),
    orderStatus: (id) => req(`/orders/${id}/status`),
    history: () => req("/orders/history"),
  };
})();
