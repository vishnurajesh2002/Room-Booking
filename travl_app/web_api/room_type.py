import frappe

@frappe.whitelist(allow_guest=True)
def get_rooms(room_type=None, only_room_types=False):
    if only_room_types:
        room_types = frappe.get_all(
            "Room",
            filters={},
            fields=["room_type"],
            distinct=True
        )
        types = list({r.room_type for r in room_types if r.room_type})
        return {"room_types": types}

    if not room_type:
        room_type = frappe.form_dict.get("room_type")

    filters = {}
    if room_type:
        filters["room_type"] = room_type

    rooms = frappe.get_all(
        "Room",
        filters=filters,
        fields=["name", "room_number", "room_type", "discription"]
    )



    return {
        "rooms": rooms,
        
    }
