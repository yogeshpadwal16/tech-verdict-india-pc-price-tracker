/* Tech Verdict India PC Price Tracker — service worker.
   App shell + price data: stale-while-revalidate, so the tracker opens
   instantly and works offline, then refreshes in the background. */
const VERSION = 'tvi-pwa-v45';
const SHELL_CACHE = VERSION + '-shell';
const RUNTIME_CACHE = VERSION + '-runtime';
/* Precache only the small shell. Large install icons and price data are
   cached at runtime when actually fetched, so first install does not
   download ~450KB of icons nobody may ever install with. */
const SHELL = [
  './index.html',
  './offline.html',
  './manifest.webmanifest',
  './logo-round-v2.png',
  './icon-192-v4.png'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(SHELL_CACHE)
      .then((cache) => cache.addAll(SHELL))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(
        keys.filter((k) => k !== SHELL_CACHE && k !== RUNTIME_CACHE)
            .map((k) => caches.delete(k))
      ))
      .then(() => self.clients.claim())
  );
});

/* Serve from cache immediately, refresh the cache from the network. */
function staleWhileRevalidate(request) {
  return caches.open(RUNTIME_CACHE).then((cache) =>
    cache.match(request).then((rt) => (rt ? rt : caches.match(request, { ignoreSearch: true }))).then((cached) => {
      const network = fetch(request).then((response) => {
        if (response && response.ok) cache.put(request, response.clone());
        return response;
      }).catch(() => cached);
      return cached || network;
    })
  );
}

self.addEventListener('fetch', (event) => {
  const { request } = event;
  if (request.method !== 'GET') return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return; // fonts / product images: network

  if (request.mode === 'navigate') {
    event.respondWith(
      fetch(request)
        .then((response) => {
          const path = url.pathname;
          const isHome = path.endsWith('/') || path.endsWith('/index.html');
          if (response && response.ok && isHome) {
            const copy = response.clone();
            caches.open(SHELL_CACHE).then((cache) => cache.put('./index.html', copy));
          }
          return response;
        })
        .catch(() => {
          const path = url.pathname;
          const isHome = path.endsWith('/') || path.endsWith('/index.html');
          if (!isHome) return caches.match('./offline.html');
          return caches.match('./index.html', { ignoreSearch: true })
            .then((cached) => cached || caches.match('./offline.html'));
        })
    );
    return;
  }

  /* Price data: network-first so daily updates show immediately;
     cache is only the offline fallback. */
  if (url.pathname.endsWith('/data/prices.json') || url.pathname.endsWith('/data/international.json')) {
    event.respondWith(
      fetch(request)
        .then((response) => {
          if (response && response.ok) {
            const copy = response.clone();
            caches.open(RUNTIME_CACHE).then((cache) => cache.put(request, copy));
          }
          return response;
        })
        .catch(() => caches.match(request, { ignoreSearch: true }))
    );
    return;
  }

  event.respondWith(staleWhileRevalidate(request));
});
