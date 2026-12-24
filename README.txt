PRIME TIPS EMPIRE — UI upgrade package

Files:
- index.html: refreshed NerdyTips-inspired presentation using the existing dark/navy and electric-green brand palette.
- main.py: original FastAPI + Firebase + PayHero backend, preserved unchanged.

Important deployment checks:
1. The frontend currently contains a placeholder PAYMENT_API_BASE URL:
   https://YOUR-NEW-WEBSITE-PAYMENTS.onrender.com
   Replace it with the actual deployed URL of your existing website payments API.
2. The backend requires FIREBASE_SERVICE_ACCOUNT_JSON and the configured PayHero environment variables.
3. Keep the existing Firebase project, Firestore collections/rules, Render environment variables and domain settings.
4. This update is a presentation-layer redesign; it does not add a live football-data provider or AI prediction engine.
5. Test login, registration, admin access, prediction publishing, VIP checkout and callback confirmation in staging before deploying.

The backend file was copied without modification.
