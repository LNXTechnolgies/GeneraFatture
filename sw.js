/* Service Worker — LNX FACTURES (PWA)
   Strategia:
   - App shell (index, logo, icone, manifest): cache-first, aggiornata in background.
   - Navigazioni: network-first con fallback alla pagina in cache (funziona offline).
   - CDN (font, jsPDF, html2canvas): stale-while-revalidate.
   Per aggiornare la cache: cambia CACHE_VERSION. */
'use strict';

const CACHE_VERSION = 'fatture-lnx-v3';

const APP_SHELL = [
  './',
  './index.html',
  './manifest.webmanifest',
  './logo.jpg',
  './favicon-16x16.png',
  './favicon-32x32.png',
  './favicon.ico',
  './apple-touch-icon.png',
  './icon-192.png',
  './icon-512.png',
  './maskable-512.png'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_VERSION)
      // allSettled: un file mancante (es. logo rinominato per un cliente) non blocca l'installazione
      .then((cache) => Promise.allSettled(APP_SHELL.map((u) => cache.add(u))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(
        keys.filter((k) => k !== CACHE_VERSION).map((k) => caches.delete(k))
      ))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const { request } = event;
  if (request.method !== 'GET') return;

  const url = new URL(request.url);

  // Navigazione: prima la rete, fallback offline sulla pagina in cache
  if (request.mode === 'navigate') {
    event.respondWith(
      fetch(request)
        .then((res) => {
          const copy = res.clone();
          caches.open(CACHE_VERSION).then((c) => c.put('./index.html', copy));
          return res;
        })
        .catch(() => caches.match('./index.html', { ignoreSearch: true }))
    );
    return;
  }

  // Stessa origine: cache-first
  if (url.origin === self.location.origin) {
    event.respondWith(
      caches.match(request, { ignoreSearch: true }).then((cached) => {
        const network = fetch(request).then((res) => {
          if (res && res.status === 200) {
            const copy = res.clone();
            caches.open(CACHE_VERSION).then((c) => c.put(request, copy));
          }
          return res;
        }).catch(() => cached);
        return cached || network;
      })
    );
    return;
  }

  // CDN/font esterni: stale-while-revalidate
  event.respondWith(
    caches.open(CACHE_VERSION).then(async (cache) => {
      const cached = await cache.match(request);
      const network = fetch(request).then((res) => {
        if (res && (res.status === 200 || res.type === 'opaque')) {
          cache.put(request, res.clone());
        }
        return res;
      }).catch(() => cached);
      return cached || network;
    })
  );
});
