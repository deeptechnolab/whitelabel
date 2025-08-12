import frappe, json, hmac, hashlib, requests, time, uuid


def on_customer_insert(doc, method):
    instance_name = doc.get("custom_instance")
    if not instance_name:
        frappe.log_error(
            f"No instance selected for Customer {doc.name}", "sync_customer"
        )
        return

    try:
        instance = frappe.get_doc("Instances", instance_name)
    except Exception as e:
        frappe.log_error(f"Instance fetch failed: {str(e)}", "sync_customer")
        return

    secret = instance.get_password("custom_instance_secret_key")
    if not secret:
        frappe.log_error(f"Secret missing on Instance {instance_name}", "sync_customer")
        return

    payload = {
        "email": doc.custom_email or None,
        "first_name": doc.customer_name,
        "source_customer": doc.name,
        "idempotency_key": doc.name,
    }

    body = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
    ts = str(int(time.time()))
    signing_string = f"{instance_name}|{ts}|{body}"
    signature = hmac.new(
        secret.encode(), signing_string.encode(), hashlib.sha256
    ).hexdigest()

    url = (
        instance.instance.rstrip("/")
        + "/api/method/distribution_management_system.public.py.api.create_user_from_remote"
    )
    headers = {
        "Content-Type": "application/json",
        "X-SYNC-SIGN": signature,
        "X-SYNC-TS": ts,
        "X-SYNC-INSTANCE": instance_name,
    }

    try:
        resp = requests.post(
            url, data=body.encode("utf-8"), headers=headers, timeout=10
        )
        resp.raise_for_status()
        frappe.logger().info(
            f"Synced Customer {doc.name} -> {instance_name}: {resp.text}"
        )
    except Exception as e:
        frappe.log_error(
            f"Sync failed for {doc.name} -> {instance_name}: {str(e)}", "sync_customer"
        )
