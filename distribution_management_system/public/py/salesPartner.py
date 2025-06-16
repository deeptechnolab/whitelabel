import frappe
from frappe.model.mapper import get_mapped_doc
from frappe.utils import nowdate  # Import for current date

@frappe.whitelist()
def salesPartnerCompany(source_name, target_doc=None):
    def set_missing_values(source, target):
        target.company_name = source.partner_name
        target.abbr = "".join(part[0].upper() for part in source.partner_name.split())
        target.country = frappe.db.get_value("Territory", source.territory, "territory_name")
        target.date_of_establishment = nowdate()  

    return get_mapped_doc(
        "Sales Partner",
        source_name,
        {
            "Sales Partner": {
                "doctype": "Company",
                "field_map": {
                    "partner_name": "company_name",
                },
            }
        },
        target_doc,
        set_missing_values,
    )
