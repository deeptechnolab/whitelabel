import requests, frappe


def createCompany(**kwargs):
    url = f"{kwargs['instance_url']}/api/method/distribution_management_system.utils.syncDistributor.create_company_as_guest"

    payload = {
        "distributor_name": kwargs["distributor_name"],
        "gstin": kwargs.get("gstin"),
        "pan": kwargs.get("pan"),
    }

    try:
        response = requests.post(url, json=payload)
        return response.json()
    except Exception as e:
        return {"status": "error", "message": str(e)}


def createUser(**kwargs):
    url = f"{kwargs['instance_url']}/api/method/distribution_management_system.utils.syncDistributor.create_user_as_guest"

    payload = {
        "firstName": frappe.db.get_value("Lead", kwargs.get("leadId"), "first_name"),
        "email": kwargs.get("email_id"),
    }

    try:
        response = requests.post(url, json=payload)
        return response.json()
    except Exception as e:
        return {"status": "error", "message": str(e)}


def mapEmployees(**kwargs):
    url = f"{kwargs['instance_url']}/api/method/distribution_management_system.utils.syncDistributor.mapEmployeeAndUsers"

    payload = {"recordId": kwargs.get("recordId")}

    try:
        response = requests.post(url, json=payload)
        return response.json()
    except Exception as e:
        return {"status": "error", "message": str(e)}
