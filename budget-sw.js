// Keeps a copy of the household budget page on the device so it opens without a connection.
// It looks after that one page only. With a connection the newest version always comes first.
const CACHE = 'household-budget-v1';
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.add(new Request(self.registration.scope, { cache: 'reload' }))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => { e.waitUntil(self.clients.claim()); });
self.addEventListener('fetch', e => {
  if (e.request.mode !== 'navigate') return;
  e.respondWith((async () => {
    const cache = await caches.open(CACHE), key = self.registration.scope;
    const fresh = fetch(e.request.url, { cache: 'no-cache' }).then(async r => { if (r.ok) await cache.put(key, r.clone()); return r; });
    const kept = await cache.match(key);
    if (!kept) return fresh;
    // on a weak signal, show the kept copy after three seconds and refresh it in the background
    const slow = new Promise(res => setTimeout(() => res(kept), 3000));
    e.waitUntil(fresh.catch(() => {}));
    return Promise.race([fresh.then(r => r.ok ? r : kept).catch(() => kept), slow]);
  })());
});
