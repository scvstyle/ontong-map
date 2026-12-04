// 페이지 서비스 워커(2026-12-04): 앱 설치(홈 화면 추가)용. 항상 네트워크 먼저라 옛 화면이 남지 않음.
// 인터넷이 끊겼을 때만 마지막으로 받은 첫 화면을 보여 줌. 지도·데이터 요청은 건드리지 않음
const C='payji-v1';
self.addEventListener('install',e=>{ self.skipWaiting(); });
self.addEventListener('activate',e=>{ e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim())); });
self.addEventListener('fetch',e=>{
  if(e.request.mode!=='navigate') return;
  const k=new URL(e.request.url).pathname;
  e.respondWith(fetch(e.request).then(r=>{ if(r.ok){ const c=r.clone(); caches.open(C).then(x=>x.put(k,c)); } return r; })
    .catch(()=>caches.match(k).then(r=>r||new Response('<meta charset=utf-8><p style="font:16px sans-serif;padding:24px">인터넷 연결을 확인해 주세요.</p>',{headers:{'content-type':'text/html; charset=utf-8'}}))));
});
