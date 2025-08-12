import frappe
import requests


def create_remote_user(doc, method):
    try:
        if doc.customer_group != "Retailer":
            if not doc.custom_instance:
                frappe.throw("No instance selected for this customer")

            instance_record = frappe.get_doc("Instances", doc.custom_instance)
            instance_url = instance_record.instance.strip().rstrip("/")
            secret_key = instance_record.get_password("custom_instance_secret_key")

            if not instance_url or not secret_key:
                frappe.throw(
                    f"Instance URL or Secret Key not configured for {doc.custom_instance}"
                )

            # Prepare payload
            payload = {
                "customer_name": doc.customer_name,
                "customer_email": doc.custom_email,
                "instance_name": doc.custom_instance,
                "secret_key": secret_key,
            }

            response = requests.post(
                f"{instance_url}/api/method/distribution_management_system.public.py.api.create_user_from_remote",
                json=payload,
                timeout=10,
            )

            response.raise_for_status()
            frappe.msgprint(
                f"Remote user created successfully on {doc.custom_instance}"
            )

    except requests.exceptions.RequestException as e:
        frappe.log_error(
            f"Sync failed for {doc.customer_name} -> {doc.custom_instance}: {str(e)}"
        )
        frappe.throw(f"Failed to sync with {doc.custom_instance}: {str(e)}")
