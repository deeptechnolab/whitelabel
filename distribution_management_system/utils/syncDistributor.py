import frappe
from distribution_management_system.utils.distributorServerConfig import (
    createCompany,
    createUser,
)


@frappe.whitelist()
def syncDistributorOnServer(**kwargs):
    company_res = createCompany(**kwargs)
    user_res = createUser(**kwargs)

    return {
        "status": "success" if company_res.get("status") == "success" and user_res.get("status") == "success" else "error",
        "company": company_res,
        "user": user_res
    }



@frappe.whitelist(allow_guest=True)
def create_company_as_guest(distributor_name, gstin=None, pan=None):
    try:
        abbr = "".join([word[0].upper() for word in distributor_name.split() if word])
        company = frappe.get_doc(
            {
                "doctype": "Company",
                "company_name": distributor_name,
                "abbr": abbr,
                "gstin": gstin,
                "pan": pan,
                "default_currency": "INR",
            }
        )
        company.insert(ignore_permissions=True)
        frappe.db.commit()
        return {"status": "success", "company": company.name}
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Guest create company failed")
        return {"status": "error", "message": str(e)}


@frappe.whitelist(allow_guest=True)
def create_user_as_guest(firstName=None, email=None):
    try:
        user = frappe.get_doc(
            {"doctype": "User", "email": email, "first_name": firstName}
        )
        user.insert(ignore_permissions=True)
        frappe.db.commit()
        return {"status": "success", "user": user.name}
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Guest create user failed")
        return {"status": "error", "message": str(e)}
