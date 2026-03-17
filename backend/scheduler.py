import json
from email_service import send_confirmation_email

def match_doctor(body_part):

    import json

    with open("doctors.json") as f:
        doctors=json.load(f)

    body_part=body_part.lower()

    matched=[]

    for doc in doctors:
        for part in doc["body_part"]:
            if part in body_part:
                matched.append(doc)
                break

    return matched


def book_slot(data):

    required = ["doctor","slot","fname","lname","dob","phone","email"]

    for field in required:
        if field not in data or data[field]=="":
            return {"error":f"{field} is required"}

    booking={
        "doctor":data["doctor"],
        "slot":data["slot"],
        "name":data["fname"]+" "+data["lname"],
        "dob":data["dob"],
        "phone":data["phone"],
        "email":data["email"]
    }

    with open("bookings.json","r") as f:
        bookings=json.load(f)

    bookings.append(booking)

    with open("bookings.json","w") as f:
        json.dump(bookings,f,indent=2)

    send_confirmation_email(
    booking["email"],
    booking["doctor"],
    booking["slot"],
    booking["name"]
    )

    return {
        "message":"Appointment booked successfully",
        "doctor":booking["doctor"],
        "slot":booking["slot"]
    }
