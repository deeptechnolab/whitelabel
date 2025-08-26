# Copyright (c) 2025, Sanskar Technolabs and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from erpnext.accounts.party import get_party_details
from frappe.contacts.doctype.contact.contact import get_contact_display_list


class Distributor(Document):
    def autoname(self):
        if self.distributor_type and self.distributor_name:
            initials = "".join(
                [word[0].upper() for word in self.distributor_type.split() if word]
            )
            self.name = f"{initials}-{self.distributor_name}"

    @frappe.whitelist()
    def get_pan_from_gstin(self):
        if not self.gstin:
            frappe.msgprint("Enter GSTIN")
            return ""
        self.pan = self.gstin[2:12]
        return self.pan

    @frappe.whitelist()
    def fetch_lead_details(self):
        self.distributor_name = frappe.db.get_value("Lead", self.id, "company_name")
        final_data = {}
        addr_list = get_party_details(party_type=self.from_doctype, party=self.id).get(
            "address_display"
        )
        contact_list = get_contact_display_list(doctype=self.from_doctype, name=self.id)
        final_data["addr"] = addr_list
        final_data["contact"] = contact_list
        return final_data
