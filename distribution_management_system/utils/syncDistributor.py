import frappe
from distribution_management_system.utils.distributorServerConfig import createCompany


@frappe.whitelist()
def syncDistributorOnServer(**kwargs):
    createCompany(**kwargs)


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
