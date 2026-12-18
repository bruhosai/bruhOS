"use strict";
// Offline shell for the local trace console. The console is served from
// 127.0.0.1 (a secure context), so a service worker may run; it only caches
// the static shell so a reload while the local server is stopped still shows
// the page's disconnected state and reconnects when the server returns.
// Trace data (/status) is never cached.
const CACHE = "bruhos-trace-console-v1";
const SHELL = [
  "/",
  "/styles.css",
  "/app.js",
  "/assets/favicon.png",
  "/assets/bruh.webp",
];
self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE).then((cache) => cache.addAll(SHELL)).then(() => self.skipWaiting()),
  );
});
self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(keys.filter((key) => key !== CACHE).map((key) => caches.delete(key))),
      )
      .then(() => self.clients.claim()),
  );
});
self.addEventListener("fetch", (event) => {
  const url = new URL(event.request.url);
  if (event.request.method !== "GET" || url.origin !== self.location.origin) return;
  if (url.pathname === "/status") return; // live trace data: network only
  // Network-first so an upgraded console is never served a stale shell;
  // the cache is only a fallback for when the local server is unreachable.
  event.respondWith(
    fetch(event.request)
      .then((response) => {
        if (response.ok) {
          const copy = response.clone();
          caches.open(CACHE).then((cache) => cache.put(event.request, copy));
        }
        return response;
      })
      .catch(async () => {
        const cached = await caches.match(event.request);
        if (cached) return cached;
        if (event.request.mode === "navigate") return caches.match("/");
        throw new Error("Offline and not cached");
      }),
  );
});
