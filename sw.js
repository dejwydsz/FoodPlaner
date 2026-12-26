// Prosty service worker: powłoka aplikacji z pamięci podręcznej. Dane i kolejkę zmian trzyma app.js.
const V = 'planer-v55';
const SHELL = ['./', 'index.html', 'app.js', 'slownik.js', 'config.js', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'auchan/planer-auchan.user.js', 'odbior.html'];
const WAIT = 2500; // ms: przy słabym zasięgu nie czekamy dłużej na sieć, tylko otwieramy kopię
self.addEventListener('install', (e) => { e.waitUntil(caches.open(V).then((c) => c.addAll(SHELL.map((p) => new Request(p, { cache: 'reload' })))).then(() => self.skipWaiting())); });
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== V).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin) return; // Supabase, fonty: bez cache
  // sieć najpierw (świeża wersja po aktualizacji); kopia, gdy offline albo sieć nie odpowiada na czas
  const net = fetch(e.request, { cache: 'no-cache' });
  e.waitUntil(net.then((r) => {
    if (r.ok && !r.redirected) { const copy = r.clone(); return caches.open(V).then((c) => c.put(e.request, copy)); }
  }).catch(() => {}));
  const saved = () => caches.match(e.request, { ignoreSearch: true }).then((m) => m || (e.request.mode === 'navigate' ? caches.match('index.html') : undefined));
  const slow = new Promise((ok) => setTimeout(ok, WAIT)).then(saved).then((m) => m || net);
  e.respondWith(Promise.race([net, slow]).catch(() => saved().then((m) => m || Response.error())));
});
