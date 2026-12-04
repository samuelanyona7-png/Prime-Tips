importScripts('https://www.gstatic.com/firebasejs/10.12.0/firebase-app-compat.js');
importScripts('https://www.gstatic.com/firebasejs/10.12.0/firebase-messaging-compat.js');

firebase.initializeApp({
  apiKey: "AIzaSyDINSqNMv5mFibnKyIGz2-sZ1AdNXHSjbY",
  authDomain: "prime1w.firebaseapp.com",
  projectId: "prime1w",
  storageBucket: "prime1w.firebasestorage.app",
  messagingSenderId: "693285671804",
  appId: "1:693285671804:web:4c2425d2134fbed1688af9"
});

const messaging = firebase.messaging();

messaging.onBackgroundMessage(payload => {
  const { title = 'Prime Tips', body = '' } = payload.notification || {};
  self.registration.showNotification(title, {
    body,
    icon: '/icon-192.png',
    badge: '/icon-192.png',
    data: payload.data || {}
  });
});

self.addEventListener('notificationclick', e => {
  e.notification.close();
  const url = (e.notification.data && e.notification.data.url) || '/';
  e.waitUntil(clients.openWindow(url));
});
