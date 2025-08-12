import frappe, json, hmac, hashlib, time


@frappe.whitelist(allow_guest=True)
def create_user_from_remote():
    raw = frappe.local.request.get_data(as_text=True)
    signature = frappe.local.request.headers.get("X-SYNC-SIGN")
    ts = frappe.local.request.headers.get("X-SYNC-TS")
    instance_name = frappe.local.request.headers.get("X-SYNC-INSTANCE")

    if not all([signature, ts, instance_name]):
        frappe.throw("Missing required headers", frappe.AuthenticationError)

    try:
        ts_int = int(ts)
    except:
        frappe.throw("Invalid timestamp", frappe.AuthenticationError)

    if abs(time.time() - ts_int) > 300:
        frappe.throw(
            "Request timestamp outside allowed window", frappe.AuthenticationError
        )

    try:
        instance = frappe.get_doc("Instances", instance_name)
    except Exception:
        frappe.throw("Instance not found", frappe.ValidationError)

    secret = instance.get_password("custom_instance_secret_key")
    if not secret:
        frappe.throw("Secret not configured for instance", frappe.AuthenticationError)

    expected = hmac.new(
        secret.encode(), f"{instance_name}|{ts}|{raw}".encode(), hashlib.sha256
    ).hexdigest()
    if not hmac.compare_digest(expected, signature):
        frappe.throw("Unauthorized", frappe.AuthenticationError)

    data = json.loads(raw)
    email = data.get("email")
    if not email:
        frappe.throw("email is required", frappe.ValidationError)

    idempotency_key = (
        data.get("idempotency_key") or data.get("source_customer") or email
    )

    if frappe.db.exists("User", email):
        return {"status": "exists", "name": email}

    user = frappe.get_doc(
        {
            "doctype": "User",
            "email": email,
            "first_name": data.get("first_name"),
            "enabled": 1,
        }
    )

    user.insert(ignore_permissions=True)  
    frappe.db.commit()
    return {"status": "created", "name": user.name}
