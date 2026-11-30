// Toll Order (formerly Bridge Tycoon) service worker: lets the game install and run offline.
// Bump VERSION whenever you upload new files so phones pick up the update.
const VERSION = 'bridge-tycoon-v5.8';
const ASSETS = [
  './',
  './index.html',
  './map-uk.js',
  './manifest.json',
  './icon.svg',
  './icon-192.png',
  './icon-512.png',
  './icon-maskable-512.png',
  './apple-touch-icon.png',
  './fonts/libre-caslon-text-latin-400-normal.woff2',
  './fonts/libre-caslon-text-latin-700-normal.woff2',
  './fonts/libre-caslon-text-latin-400-italic.woff2',
  './fonts/oswald-latin-500-normal.woff2',
  './fonts/courier-prime-latin-400-normal.woff2',
];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(VERSION).then((c) => c.addAll(ASSETS)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== VERSION).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  // Pages and the map data: try the network first so updates arrive, fall back to the cache offline.
  const url = new URL(req.url);
  if (req.mode === 'navigate' || url.pathname.endsWith('map-uk.js')) {
    e.respondWith(
      fetch(req)
        .then((res) => { const copy = res.clone(); caches.open(VERSION).then((c) => c.put(req.mode === 'navigate' ? './index.html' : req, copy)); return res; })
        .catch(() => caches.match(req.mode === 'navigate' ? './index.html' : req))
    );
    return;
  }
  // Everything else: cache first.
  e.respondWith(caches.match(req).then((hit) => hit || fetch(req)));
});
