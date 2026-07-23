/* BUDZ PWA service worker — cache-first shell, network-first menu. */
const CACHE = "budz-v1";
const SHELL = [
  "/",
  "/css/tokens.css",
  "/css/app.css",
  "/js/api.js",
  "/js/app.js",
  "/manifest.webmanifest",
];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  // API: network-first so menu/status stay fresh.
  if (url.pathname.startsWith("/api/")) {
    e.respondWith(fetch(e.request).catch(() => caches.match(e.request)));
    return;
  }
  // Shell: cache-first.
  e.respondWith(caches.match(e.request).then((r) => r || fetch(e.request)));
});
