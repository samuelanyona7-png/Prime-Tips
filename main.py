import os, re, json, secrets, base64, logging
from datetime import datetime, timedelta, timezone
from typing import Any
import httpx
import firebase_admin
from firebase_admin import credentials, auth, firestore
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("pte-web-payments")
PAYHERO_URL = "https://backend.payhero.co.ke/api/v2"
PAYHERO_AUTH_TOKEN = os.getenv("PAYHERO_AUTH_TOKEN", "").strip()
PAYHERO_API_USERNAME = os.getenv("PAYHERO_API_USERNAME", "").strip()
PAYHERO_API_PASSWORD = os.getenv("PAYHERO_API_PASSWORD", "").strip()
PAYHERO_CHANNEL_ID = os.getenv("PAYHERO_CHANNEL_ID", "").strip()
PAYHERO_CREDENTIAL_ID = os.getenv("PAYHERO_CREDENTIAL_ID", "").strip()
PUBLIC_URL = os.getenv("PUBLIC_URL", "").rstrip("/")
CORS_ORIGINS = [x.strip() for x in os.getenv(
    "CORS_ORIGINS",
    "https://primetips.site,https://www.primetips.site",
).split(",") if x.strip()]

if not firebase_admin._apps:
    raw = os.getenv("FIREBASE_SERVICE_ACCOUNT_JSON", "").strip()
    if not raw:
        raise RuntimeError("FIREBASE_SERVICE_ACCOUNT_JSON is required")
    try:
        service_account = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise RuntimeError("FIREBASE_SERVICE_ACCOUNT_JSON must be valid JSON") from exc
    firebase_admin.initialize_app(credentials.Certificate(service_account))
db = firestore.client()
app = FastAPI(title="PRIME TIPS EMPIRE Website Payments", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_credentials=False, allow_methods=["GET", "POST", "OPTIONS"], allow_headers=["Authorization", "Content-Type"])

class CheckoutRequest(BaseModel):
    plan: str = Field(min_length=1, max_length=60)
    phone: str = Field(min_length=9, max_length=16)

def payhero_headers():
    if PAYHERO_API_USERNAME and PAYHERO_API_PASSWORD and not PAYHERO_AUTH_TOKEN:
        raw = f"{PAYHERO_API_USERNAME}:{PAYHERO_API_PASSWORD}".encode()
        auth_header = "Basic " + base64.b64encode(raw).decode()
    else:
        token = re.sub(r"^(basic|bearer)\s+", "", PAYHERO_AUTH_TOKEN, flags=re.I).strip().strip('"').strip("'")
        auth_header = "Basic " + (base64.b64encode(token.encode()).decode() if ":" in token else token)
    return {"Authorization": auth_header, "Content-Type": "application/json"}

def normalize_phone(value: str):
    p = re.sub(r"[\s+()\-]", "", value)
    if p.startswith("254") and len(p) == 12: p = "0" + p[3:]
    elif len(p) == 9 and p[0] in "17": p = "0" + p
    if not re.fullmatch(r"0[17]\d{8}", p): return None
    return "254" + p[1:]

def verify_user(authorization: str | None):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Please sign in first.")
    try: return auth.verify_id_token(authorization[7:])
    except Exception: raise HTTPException(401, "Your session expired. Please sign in again.")

def status_value(payload: Any):
    if not isinstance(payload, dict): return ""
    for key in ("status", "Status", "transaction_status", "TransactionStatus"):
        val = payload.get(key)
        if isinstance(val, str) and val.strip(): return val.strip().upper()
    for key in ("response", "data", "result"):
        if isinstance(payload.get(key), dict):
            val = status_value(payload[key])
            if val: return val
    return ""

@app.get("/health")
async def health(): return {"ok": True, "service": "pte-website-payments"}

@app.post("/api/checkout")
async def checkout(body: CheckoutRequest, authorization: str | None = Header(default=None)):
    user = verify_user(authorization)
    if not (PAYHERO_AUTH_TOKEN or (PAYHERO_API_USERNAME and PAYHERO_API_PASSWORD)) or not PAYHERO_CHANNEL_ID.isdigit():
        raise HTTPException(503, "M-Pesa checkout is not configured. Contact support.")
    phone = normalize_phone(body.phone)
    if not phone: raise HTTPException(400, "Enter a valid Kenyan M-Pesa number.")
    settings = db.collection("settings").document("site").get()
    packages = (settings.to_dict() or {}).get("packages", []) if settings.exists else []
    plan = next((p for p in packages if isinstance(p, dict) and str(p.get("name", "")).casefold() == body.plan.casefold()), None)
    if not plan:
        raise HTTPException(400, "That VIP package is unavailable. Refresh the page and try again.")
    try:
        amount = int(plan.get("price", 0)); days = int(plan.get("days", 0))
    except (TypeError, ValueError): raise HTTPException(400, "Invalid VIP package configuration.")
    if amount < 1 or days < 1 or amount > 1000000 or days > 36500:
        raise HTTPException(400, "Invalid VIP package configuration.")
    ref = "PTEWEB" + secrets.token_hex(8).upper()
    order = {"uid": user["uid"], "email": user.get("email", ""), "plan": str(plan.get("name")), "amount": amount, "days": days, "phone": phone, "status": "PENDING", "createdAt": firestore.SERVER_TIMESTAMP, "externalRef": ref}
    db.collection("web_payment_orders").document(ref).create(order)
    payload = {"amount": amount, "phone_number": phone, "channel_id": int(PAYHERO_CHANNEL_ID), "provider": "m-pesa", "external_reference": ref, "customer_name": (user.get("email") or "PRIME TIPS")[:40], "callback_url": os.getenv("PAYHERO_CALLBACK_URL", PUBLIC_URL + "/payhero/callback")}
    if PAYHERO_CREDENTIAL_ID: payload["credential_id"] = PAYHERO_CREDENTIAL_ID
    try:
        async with httpx.AsyncClient(timeout=25) as client:
            response = await client.post(PAYHERO_URL + "/payments", headers=payhero_headers(), json=payload)
        data = response.json() if "json" in response.headers.get("content-type", "") else {}
        if response.status_code >= 400 or not data.get("reference"):
            raise RuntimeError("PayHero did not return a payment reference")
        db.collection("web_payment_orders").document(ref).update({"payheroReference": str(data["reference"]), "checkoutId": data.get("CheckoutRequestID") or data.get("checkout_request_id") or ""})
        return {"ok": True, "reference": ref}
    except Exception:
        log.exception("Could not start PayHero checkout for %s", ref)
        db.collection("web_payment_orders").document(ref).update({"status": "FAILED"})
        raise HTTPException(502, "Could not start M-Pesa checkout. Please try again.")

@app.get("/api/order-status/{reference}")
async def order_status(reference: str, authorization: str | None = Header(default=None)):
    user = verify_user(authorization)
    snap = db.collection("web_payment_orders").document(reference).get()
    if not snap.exists or snap.to_dict().get("uid") != user["uid"]: raise HTTPException(404, "Order not found.")
    return {"status": snap.to_dict().get("status", "PENDING")}

@app.post("/payhero/callback")
async def payhero_callback(request: Request):
    payload = await request.json()
    data = payload.get("response") if isinstance(payload, dict) and isinstance(payload.get("response"), dict) else payload
    if not isinstance(data, dict): raise HTTPException(400, "Invalid callback")
    ref = data.get("ExternalReference") or data.get("external_reference") or payload.get("external_reference")
    if not ref or not str(ref).startswith("PTEWEB"): return {"ok": True, "ignored": True}
    order_ref = str(ref)
    order_doc = db.collection("web_payment_orders").document(order_ref)
    snap = order_doc.get()
    if not snap.exists: return {"ok": True, "ignored": True}
    order = snap.to_dict()
    if order.get("status") == "PAID": return {"ok": True, "alreadyProcessed": True}
    payhero_ref = order.get("payheroReference") or data.get("reference") or payload.get("reference")
    if not payhero_ref: return {"ok": True, "pending": True}
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.get(PAYHERO_URL + "/transaction-status", headers=payhero_headers(), params={"reference": payhero_ref})
            response.raise_for_status(); verified = response.json()
    except Exception:
        log.exception("PayHero verification failed for %s", order_ref)
        return {"ok": True, "pending": True}
    status = status_value(verified)
    if status in {"SUCCESS", "COMPLETED", "PAID"}:
        # A successful provider status is required; never trust callback text alone.
        transaction = db.transaction()
        @firestore.transactional
        def apply_paid(txn):
            latest = order_doc.get(transaction=txn)
            if not latest.exists or latest.to_dict().get("status") == "PAID": return
            current = latest.to_dict()
            user_ref = db.collection("users").document(current["uid"])
            user_snap = user_ref.get(transaction=txn)
            existing = user_snap.to_dict() or {}
            now = datetime.now(timezone.utc)
            current_vip = existing.get("vipUntil")
            if hasattr(current_vip, "timestamp") and current_vip.timestamp() > now.timestamp():
                base = current_vip
            else: base = now
            until = base + timedelta(days=int(current["days"]))
            txn.set(user_ref, {"email": current.get("email", ""), "vipUntil": until, "vipPaymentRef": order_ref, "vipPlan": current.get("plan", "")}, merge=True)
            txn.update(order_doc, {"status": "PAID", "paidAt": firestore.SERVER_TIMESTAMP, "verifiedStatus": status})
        apply_paid(transaction)
    elif status in {"FAILED", "CANCELLED", "CANCELED", "REJECTED", "EXPIRED"}:
        order_doc.update({"status": "FAILED", "verifiedStatus": status})
    return {"ok": True}
