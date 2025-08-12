import frappe
from datetime import datetime, timedelta

DATETIME_FMT = "%Y-%m-%d %H:%M:%S"


@frappe.whitelist(allow_guest=True)
def create_booking():
    data = frappe.request.get_json() or {}

    required = ["name", "contact", "duration", "check_in_time", "room"]
    for r in required:
        if not data.get(r):
            return {"error": f"{r} is required."}

    try:
        name = data["name"]
        contact = data["contact"]
        duration = int(data["duration"])
        check_in_time = datetime.strptime(data["check_in_time"], DATETIME_FMT)
        room_number = data["room"]
    except Exception:
        frappe.throw("Invalid data format for duration or check-in time")

    check_out_time = check_in_time + timedelta(hours=duration)
    



    # Create Booking Room doc
    booking = frappe.get_doc({
        "doctype": "Booking Room",
        "name1": name,
        "contact_number": contact,
        "time_period": duration,
        "room": room_number,
        "check_in_time": check_in_time.strftime(DATETIME_FMT),
        "check_out_time": check_out_time.strftime(DATETIME_FMT),
        "location": data.get("location"),
        "status": "Scheduled",  # Default. Will be updated by cron
        "booking_date_and_time": datetime.now()
 
    })
    try:
        booking.insert()
        booking.submit()
    except Exception as e:
        frappe.log_error(f"Booking creation failed: {e}")
        return {"error": f"Booking creation failed: {str(e)}"}


    return {
        "message": "Booking created",
        "check_out_time": check_out_time.strftime(DATETIME_FMT),
        "booking_id": booking.name
    }


@frappe.whitelist()
def update_booking_room_status(booking_id, status):
    try:
        booking = frappe.get_doc("Booking Room", booking_id)
        booking.status = status
        booking.save(ignore_permissions=True)
        frappe.db.commit()
        frappe.logger("booking").info(f"Booking Room {booking_id} status updated to {status}")
    except Exception as e:
        frappe.log_error(f"Failed to update Booking Room {booking_id} to {status}: {e}")


import frappe
from datetime import datetime, timedelta

@frappe.whitelist(allow_guest=True)
def process_booking_statuses():
    from frappe.utils import now_datetime
    now = now_datetime()
    frappe.logger("booking").info(f"Running booking status processor at {now}")

    bookings = frappe.get_all("Booking Room", filters={"docstatus": 1}, fields=[
        "name1", "status", "check_in_time", "check_out_time"
    ])
    print("hiiiiiiiiiiiiiiiiii",bookings)

    for b in bookings:
        print(b)
        try:
            check_in = datetime.strptime(b["check_in_time"], DATETIME_FMT)
            check_out = datetime.strptime(b["check_out_time"], DATETIME_FMT)
            cleaning_end = check_out + timedelta(minutes=30)
            print(f">>> >>>>>>>>>>>>>>>>Booking {b['name1']} updated to Check In")


            if b["status"] == "Available" and check_in <= now < check_out:
                update_booking_room_status(b["name1"], "Check In")
                print(f">>> >>>>>>>>>>>>>>>>Booking {b['name1']} updated to Check In")

            elif b["status"] == "Check In" and check_out <= now < cleaning_end:
                update_booking_room_status(b["name1"], "Cleaning")
                print(f">>> Booking {b['name1']} updated to Cleaning")

            elif b["status"] == "Cleaning" and now >= cleaning_end:
                update_booking_room_status(b["name1"], "Available")
                print(f">>> Booking {b['name1']} updated to Available")

        except Exception as e:
            frappe.log_error(f"Error in booking status update for {b['name1']}: {e}")
