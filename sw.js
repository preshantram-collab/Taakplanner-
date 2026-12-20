/* Taakplanner service worker: bewaart data en bibliotheken voor een snelle start.
   index.html en version.json gaan altijd eerst naar het netwerk, zodat updates direct binnenkomen. */
const C='tp-cache-v1';
self.addEventListener('install',e=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=='GET')return;
  const isData=u.origin===location.origin&&/\/data\//.test(u.pathname);
  if(/notams\.json$/.test(u.pathname))return; /* NOTAM's altijd vers van het netwerk */
  const isLib=/cdnjs\.cloudflare\.com|fonts\.(googleapis|gstatic)\.com/.test(u.host);
  if(!(isData||isLib))return;
  e.respondWith(caches.open(C).then(async c=>{
    const hit=await c.match(e.request);
    const net=fetch(e.request).then(r=>{if(r.ok||r.type==='opaque')c.put(e.request,r.clone());return r}).catch(()=>hit);
    if(hit){if(isData)e.waitUntil(net);return hit}
    return net;
  }));
});
