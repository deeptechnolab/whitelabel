import frappe
from frappe import _


@frappe.whitelist(allow_guest=True)
def create_user_from_remote(
    customer_name,
    customer_email,
    secret_key=None,
    instance_name=None,
):
    try:
        if not instance_name:
            frappe.throw(_("Instance Name is required"))

        instance_record = frappe.get_doc("Instances", instance_name)
        correct_secret = instance_record.get_password("custom_instance_secret_key")

        if secret_key != correct_secret:
            frappe.throw(_("Invalid Secret Key"))

        if frappe.db.exists("User", customer_email):
            return {"status": "exists", "message": "User already exists"}

        user = frappe.get_doc(
            {
                "doctype": "User",
                "email": customer_email,
                "first_name": customer_name,
                "send_welcome_email": 0,
                "enabled": 1,
            }
        )
        user.insert(ignore_permissions=True)

        return {"status": "success", "message": "User created successfully"}

    except Exception as e:
        frappe.log_error(f"User creation failed: {str(e)}", "Remote User Sync Error")
        frappe.throw(_("User creation failed: {0}").format(str(e)))
