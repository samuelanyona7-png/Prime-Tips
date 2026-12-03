
```javascript
importScripts('https://www.gstatic.com/firebasejs/10.12.0/firebase-app-compat.js');
importScripts('https://www.gstatic.com/firebasejs/10.12.0/firebase-messaging-compat.js');
firebase.initializeApp({apiKey:"AIzaSyDINSqNMv5mFibnKyIGz2-sZ1AdNXHSjbY",authDomain:"prime1w.firebaseapp.com",projectId:"prime1w",storageBucket:"prime1w.firebasestorage.app",messagingSenderId:"693285671804",appId:"1:693285671804:web:4c2425d2134fbed1688af9"});
const messaging = firebase.messaging();
messaging.onBackgroundMessage((p)=>{
  self.registration.showNotification(p.notification?.title||p.data?.title||'Prime Tips Alert',{
    body:p.notification?.body||p.data?.body||'New update on Prime Tips!',icon:'/icon-192.png',badge:'/icon-192.png',data:{url:p.data?.url||'/'}
  });
});
self.addEventListener('notificationclick',(e)=>{
  e.notification.close();
  const u=new URL(e.notification.data?.url||'/',self.location.origin).href;
  e.waitUntil(clients.matchAll({type:'window',includeUncontrolled:true}).then(l=>{for(const c of l)if(c.url===u&&'focus'in c)return c.focus();if(clients.openWindow)return clients.openWindow(u);}));
});

<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0"><meta name="theme-color" content="#0B162C"><title>404 — PRIME TIPS</title><style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#F4F6FA;color:#090D16;font-family:system-ui,sans-serif;padding:20px;text-align:center}.box{max-width:440px;background:#fff;border:1px solid #E2E8F0;border-top:4px solid #0B162C;border-radius:12px;padding:30px}a{display:inline-block;background:#0B162C;color:#fff;text-decoration:none;padding:10px 18px;border-radius:8px;font-weight:700;margin-top:12px}</style></head><body><div class="box"><h1>404 — Page Not Found</h1><p style="color:#64748B">This Prime Tips page does not exist or moved.</p><a href
