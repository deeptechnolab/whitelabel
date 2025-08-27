import frappe
from distribution_management_system.utils.distributorServerConfig import (
    createCompany,
    createUser,
    mapEmployees,
)


@frappe.whitelist()
def syncDistributorOnServer(**kwargs):
    try:
        frappe.publish_realtime("sync_progress", {"step": "company", "status": "started"})
        company_res = createCompany(**kwargs)
        frappe.publish_realtime("sync_progress", {"step": "company", "status": company_res.get("status")})

        frappe.publish_realtime("sync_progress", {"step": "user", "status": "started"})
        user_res = createUser(**kwargs)
        frappe.publish_realtime("sync_progress", {"step": "user", "status": user_res.get("status")})

        frappe.publish_realtime("sync_progress", {"step": "employees", "status": "started"})
        employee_res = mapEmployees(**kwargs)
        frappe.publish_realtime("sync_progress", {"step": "employees", "status": employee_res.get("status")})

        overall_status = (
            "success"
            if company_res.get("status") == "success"
            and user_res.get("status") == "success"
            and employee_res.get("status") == "success"
            else "error"
        )

        frappe.publish_realtime("sync_progress", {"step": "done", "status": overall_status})

        return {"status": overall_status}

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Sync Distributor Error")
        frappe.publish_realtime("sync_progress", {"step": "error", "message": str(e)})
        return {"status": "error", "message": str(e)}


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


@frappe.whitelist(allow_guest=True)
def mapEmployeeAndUsers(recordId=None):
    try:
        if not recordId:
            return {"status": "error", "message": "Missing recordId"}

        distributor = frappe.get_doc("Distributor", recordId)
        for row in distributor.get("employees"):
            email = row.user_id
            firstName = row.first_name
            employeeId = row.employee
            # Creating User
            user = frappe.db.exists("User", {"email": email})
            if not user:
                user_doc = frappe.get_doc(
                    {
                        "doctype": "User",
                        "email": email,
                        "first_name": firstName or email.split("@")[0],
                    }
                )
                user_doc.insert(ignore_permissions=True)
                frappe.db.commit()
            # mapping user to employee
            employee = frappe.db.exists("Employee", {"user_id": user})
            if not employee:
                employee_doc = frappe.get_doc(
                    {
                        "doctype": "Employee",
                        "first_name": firstName,
                        "date_of_birth": frappe.db.get_value(
                            "Employee", employeeId, "date_of_birth"
                        ),
                        "date_of_joining": frappe.db.get_value(
                            "Employee", employeeId, "date_of_joining"
                        ),
                        "designation": frappe.db.get_value(
                            "Employee", employeeId, "designation"
                        ),
                        "holiday_list": frappe.db.get_value(
                            "Employee", employeeId, "holiday_list"
                        ),
                        "default_shift": frappe.db.get_value(
                            "Employee", employeeId, "default_shift"
                        ),
                        "ctc": frappe.db.get_value("Employee", employeeId, "ctc"),
                        "custom_salary_structure": frappe.db.get_value(
                            "Employee", employeeId, "custom_salary_structure"
                        ),
                    }
                )
                employee_doc.insert(ignore_permissions=True)
                frappe.db.commit()
            return {"status": "Success"}
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "mapEmployeeAndUsers failed")
        return {"status": "error", "message": str(e)}
