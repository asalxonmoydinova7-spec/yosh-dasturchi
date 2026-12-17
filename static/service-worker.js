/* Yoş dasturçi — service worker (PWA).
   /service-worker.js manzilidan beriladi, şuning uçun butun saytni boşqaradi.
   Strategiya:
   - sahifalar va sayt fayllari: avval tarmoq (doim yangi), internet bōlmasa — saqlangan nusxa;
   - şriftlar va CDN kutubxonalari (Prism, Mermaid): avval saqlangan nusxa (tez);
   - /api/ sōrovlari va Pyodide (juda katta) saqlanmaydi. */
const VERSION = "yd-v10";
const PAGES = `${VERSION}-pages`;
const ASSETS = `${VERSION}-assets`;
const OFFLINE = "/static/offline.html";
const CORE = [
  OFFLINE,
  "/manifest.json",
  "/static/css/main.css",
  "/static/css/widgets.css",
  "/static/css/games.css",
  "/static/css/extra.css",
  "/static/css/community.css",
  "/static/css/mobile.css",
  "/static/css/exam.css",
  "/static/css/materials.css",
  "/static/js/app.js",
  "/static/js/community.js",
  "/static/js/auth.js",
  "/static/js/sync.js",
  "/static/js/runner.js",
  "/static/js/code-runner.js",
  "/static/js/widgets.js",
  "/static/js/exam.js",
  "/static/js/certificate.js",
  "/static/js/materials.js",
  "/static/icons/icon.svg",
  "/static/icons/icon-192.png",
  "/static/icons/favicon-32.png",
];
const CDN_HOSTS = ["fonts.googleapis.com", "fonts.gstatic.com", "cdnjs.cloudflare.com", "cdn.jsdelivr.net"];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(ASSETS)
      .then((cache) => Promise.all(CORE.map((url) => cache.add(url).catch(() => null))))
      .then(() => self.skipWaiting()),
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((key) => !key.startsWith(VERSION)).map((key) => caches.delete(key))))
      .then(() => self.clients.claim()),
  );
});

async function networkFirst(request, cacheName) {
  const cache = await caches.open(cacheName);
  try {
    const response = await fetch(request);
    if (response.ok && response.type === "basic") cache.put(request, response.clone());
    return response;
  } catch (error) {
    const cached = await cache.match(request, { ignoreVary: true }) || await caches.match(request, { ignoreVary: true });
    if (cached) return cached;
    if (request.mode === "navigate") return (await caches.match(OFFLINE)) || Response.error();
    throw error;
  }
}

async function cacheFirst(request) {
  const cached = await caches.match(request);
  if (cached) return cached;
  const response = await fetch(request);
  if (response.ok || response.type === "opaque") {
    const cache = await caches.open(ASSETS);
    cache.put(request, response.clone());
  }
  return response;
}

self.addEventListener("fetch", (event) => {
  const { request } = event;
  if (request.method !== "GET") return;
  const url = new URL(request.url);
  if (url.origin === self.location.origin) {
    // /api/ va /auth/ (kiriş, sessiya) heç qaçon saqlanmaydi — har doim to‘ḡridan-to‘ḡri serverga
    if (url.pathname.startsWith("/api/") || url.pathname.startsWith("/auth/") || url.pathname === "/service-worker.js") return;
    event.respondWith(networkFirst(request, request.mode === "navigate" ? PAGES : ASSETS));
    return;
  }
  if (CDN_HOSTS.includes(url.hostname) && !url.pathname.includes("/pyodide/")) {
    event.respondWith(cacheFirst(request));
  }
});
