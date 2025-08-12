import frappe
from travl_app.web_api.name import get_company_webpage_name

def get_context(context):
    # context.no_cache = True
    # context.csrf_token = frappe.sessions.get_csrf_token()

    context.company_webpage_name = get_company_webpage_name()
    


    return context
