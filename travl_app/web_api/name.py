import frappe

@frappe.whitelist(allow_guest=True)
def get_company_webpage_name():
    try:
        company_name = frappe.defaults.get_user_default("Company")
        if not company_name:
            return {"success": False, "message": "Company not set for user"}

        company = frappe.get_doc("Company", company_name)
        return {
            "success": True,
            "webpage_name": company.webpage_name or "Travlounge"
        }

    except Exception as e:
        frappe.log_error(f"Error in get_company_webpage_name: {e}")
        return {"success": False, "message": "Error fetching company webpage name"}
