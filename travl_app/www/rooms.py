import frappe
from travl_app.web_api.room_type import get_rooms
from travl_app.web_api.name import get_company_webpage_name
from datetime import datetime
from travl_app.web_api.avilable import get_room_bookings  

def get_context(context):
    context.no_cache = True
    context.csrf_token = frappe.sessions.get_csrf_token()

    room_type = frappe.form_dict.get("room_type")

    # Get rooms of selected type
    response = get_rooms(room_type)
    context.rooms = response.get("rooms", [])
    context.room_layout = context.rooms

    # Room Types
    context.room_types = frappe.get_all("Room Type", fields=["name"])
    context.selected_room_type = room_type or ""

    # Webpage company name
    context.company_webpage_name = get_company_webpage_name()

    # Get current datetime in the required format
    DATETIME_FMT = "%Y-%m-%d %H:%M:%S"
    now = datetime.now().strftime(DATETIME_FMT)

    # Call get_room_bookings API
    status_data = frappe.call(
        "travl_app.web_api.avilable.get_room_bookings",  
        {"datetime": now}
    )

    # Create a mapping from room to status
    room_status_map = {}
    for entry in status_data:
        room_status_map[entry["room"]] = entry["status"]

    # ✅Attach status to each room in context.rooms
    for room in context.rooms:
        room["status"] = room_status_map.get(room["name"], "Available")

    return context
