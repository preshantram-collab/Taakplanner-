/* Taakplanner service worker — waterdicht offline.
   - App, bibliotheken en lettertypen worden bij installatie bewaard (precache).
   - index.html gaat eerst naar het netwerk (voor updates) en valt offline terug op de cache.
   - Data (keerpunten/luchtruim) wordt bewaard zodra ze één keer geladen is.
   - NOTAM's gaan eerst naar het netwerk, met de laatst bekende als terugval.
   - Kaarttegels komen in een eigen cache (tp-tiles) en worden offline uit de cache geserveerd. */

const APP = 'tp-app-v2';
const LIB = 'tp-lib-v2';
const DATA = 'tp-data-v2';
const TILES = 'tp-tiles-v1';
const KEEP = [APP, LIB, DATA, TILES];

const SHELL = [
  './', 'index.html', 'manifest.webmanifest',
  'icons/favicon.svg', 'icons/favicon-32.png', 'icons/apple-touch-icon.png',
  'icons/icon-192.png', 'icons/icon-512.png', 'icons/icon.svg'
];
const LIBS = [
  'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js',
  'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css',
  'https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600;700&family=Barlow+Condensed:wght@600;700&family=Rajdhani:wght@600;700&display=swap'
];

const TILE_HOST = /basemaps\.cartocdn\.com|tile\.opentopomap\.org|tile\.openstreetmap\.org|server\.arcgisonline\.com|api\.tiles\.openaip\.net/;
const LIB_HOST = /cdnjs\.cloudflare\.com|fonts\.(googleapis|gstatic)\.com/;

async function cachePut(cache, req) {
  try {
    const r = await fetch(req, LIB_HOST.test(new URL(req.url).host) || TILE_HOST.test(new URL(req.url).host) ? { mode: 'no-cors' } : undefined);
    if (r && (r.ok || r.type === 'opaque')) await cache.put(req, r.clone());
    return r;
  } catch (e) { return null; }
}

self.addEventListener('install', e => {
  e.waitUntil((async () => {
    const app = await caches.open(APP);
    await Promise.allSettled(SHELL.map(u => app.add(new Request(u, { cache: 'reload' }))));
    const lib = await caches.open(LIB);
    await Promise.allSettled(LIBS.map(u => cachePut(lib, new Request(u, { mode: 'no-cors' }))));
    self.skipWaiting();
  })());
});

self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    const names = await caches.keys();
    await Promise.all(names.filter(n => !KEEP.includes(n)).map(n => caches.delete(n)));
    await self.clients.claim();
  })());
});

self.addEventListener('message', e => {
  const d = e.data || {};
  if (d.type === 'clearTiles') e.waitUntil(caches.delete(TILES).then(() => e.source && e.source.postMessage({ type: 'tilesCleared' })));
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  let u; try { u = new URL(req.url); } catch (_) { return; }
  const sameOrigin = u.origin === location.origin;
  const isShell = sameOrigin && (req.mode === 'navigate' || /(^|\/)(index\.html)?$/.test(u.pathname) || /manifest\.webmanifest$|\/icons\//.test(u.pathname));
  const isData = sameOrigin && /\/data\//.test(u.pathname);
  const isNotam = /notams\.json$/.test(u.pathname);
  const isTile = TILE_HOST.test(u.host);
  const isLib = LIB_HOST.test(u.host);
  if (!(isShell || isData || isTile || isLib)) return;

  // Kaarttegels en bibliotheken: eerst uit de cache (snel en offline), anders ophalen en bewaren.
  if (isTile || isLib) {
    e.respondWith((async () => {
      const cache = await caches.open(isTile ? TILES : LIB);
      const hit = await cache.match(req);
      if (hit) return hit;
      const net = await cachePut(cache, req);
      return net || Response.error();
    })());
    return;
  }

  // App-schil en index.html: eerst het netwerk (voor updates), anders de cache.
  if (isShell) {
    e.respondWith((async () => {
      const cache = await caches.open(APP);
      try {
        const net = await fetch(req);
        if (net && net.ok) cache.put(req, net.clone());
        return net;
      } catch (_) {
        return (await cache.match(req)) || (await cache.match('index.html')) || (await cache.match('./')) || Response.error();
      }
    })());
    return;
  }

  // NOTAM's: eerst het netwerk, met de laatst bekende als terugval.
  if (isNotam) {
    e.respondWith((async () => {
      const cache = await caches.open(DATA);
      try {
        const net = await fetch(req);
        if (net && net.ok) cache.put(req, net.clone());
        return net;
      } catch (_) { return (await cache.match(req)) || Response.error(); }
    })());
    return;
  }

  // Overige data (keerpunten/luchtruim): uit de cache, op de achtergrond verversen.
  e.respondWith((async () => {
    const cache = await caches.open(DATA);
    const hit = await cache.match(req);
    const net = cachePut(cache, req).then(r => r || hit);
    if (hit) { e.waitUntil(net); return hit; }
    return (await net) || Response.error();
  })());
});
