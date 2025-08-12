import frappe
from datetime import datetime, timedelta

@frappe.whitelist(allow_guest=True)
def get_room_bookings(datetime_str=None, room_type=None):
    DATETIME_FMT = "%Y-%m-%d %H:%M:%S"
    now = datetime.now()

    if datetime_str:
        try:
            now = datetime.strptime(datetime_str, DATETIME_FMT)
        except:
            pass

    # Filter rooms by type if provided
    room_filters = {}
    if room_type:
        room_filters["room_type"] = room_type

    
    all_rooms = frappe.get_all(
        "Room",
        fields=["name", "discription"],  # <-- match DocType field name exactly
        filters=room_filters
    )

    
    bookings = frappe.get_all(
        "Booking Room",
        fields=["room", "check_in_time", "check_out_time"],
        filters={"docstatus": 1}
    )

    # Default all rooms to Available
    room_status_map = {r.name: "Available" for r in all_rooms}

    # Determine status for each booking
    for b in bookings:
        check_in = datetime.strptime(b.check_in_time, DATETIME_FMT)
        check_out = datetime.strptime(b.check_out_time, DATETIME_FMT)
        cleaning_end = check_out + timedelta(minutes=30)

        if check_in <= now < check_out:
            room_status_map[b.room] = "Check In"
        elif check_out <= now < cleaning_end:
            room_status_map[b.room] = "Cleaning"

   
    results = []
    for r in all_rooms:
        results.append({
            "room": r.name,
            "discription": r.discription,  
            "status": room_status_map[r.name]
        })

    return results
