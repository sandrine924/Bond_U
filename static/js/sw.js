const VERSION = 'bondu-v1';
const SHELL = [
  '/',
  '/static/css/style.css',
  '/static/js/offline.js',
];
// Pages we want cached for cold offline load (only learner/public ones)
const PAGES = [
  '/',
  '/about/',
  '/how-it-works/',
  '/resources/',
  '/learn/',
  '/learn/dashboard/',
  '/ask/',
];

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(VERSION).then((c) =>
      c.addAll(SHELL).then(() =>
        Promise.all(PAGES.map((u) => c.add(u).catch(() => null)))
      )
    )
  );
  self.skipWaiting();
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== VERSION).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url);

  // Never cache staff pages or API writes
  if (url.pathname.startsWith('/institution/') ||
      url.pathname.startsWith('/admin/') ||
      url.pathname.startsWith('/accounts/') ||
      e.request.method !== 'GET') {
    return;
  }

  // Static assets: stale-while-revalidate
  if (url.pathname.startsWith('/static/')) {
    e.respondWith(
      caches.match(e.request).then((hit) => {
        const fresh = fetch(e.request).then((res) => {
          caches.open(VERSION).then((c) => c.put(e.request, res.clone()));
          return res;
        }).catch(() => hit);
        return hit || fresh;
      })
    );
    return;
  }

  // Learner/public pages: network-first, fall back to cache, then '/' as last resort
  e.respondWith(
    fetch(e.request).then((res) => {
      if (res.ok && (url.pathname.match(/^\/(learn|about|how-it-works|resources|ask)/) ||
                     url.pathname === '/')) {
        caches.open(VERSION).then((c) => c.put(e.request, res.clone()));
      }
      return res;
    }).catch(() =>
      caches.match(e.request).then((r) => r || caches.match('/'))
    )
  );
});