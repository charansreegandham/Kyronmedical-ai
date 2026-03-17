from ai_service import get_ai_response
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from scheduler import match_doctor, book_slot
from voice_service import start_voice_call
import sys
import os
import json

sys.path.append(os.path.dirname(__file__))

app = Flask(
    __name__,
    static_folder="frontend",
    static_url_path=""
)

CORS(app)


@app.route("/")
def home():
    return send_from_directory("frontend", "index.html")


@app.route("/match", methods=["POST"])
def match():
    body_part = request.json["body_part"]
    doctor = match_doctor(body_part)

    if doctor is None:
        return jsonify({"message": "Sorry, we do not treat that body part."})

    return jsonify(doctor)


@app.route("/chat", methods=["POST"])
def chat():
    message = request.json["message"]
    reply = get_ai_response(message)
    return jsonify({"reply": reply})


@app.route("/slots", methods=["POST"])
def slots():
    body_part = request.json["body_part"].lower()

    with open("doctors.json") as f:
        doctors = json.load(f)

    matched = []

    for doc in doctors:
        for part in doc["body_part"]:
            if part in body_part:
                matched.append(doc)
                break

    return jsonify(matched)


@app.route("/book", methods=["POST"])
def book():
    data = request.json
    booking = book_slot(data)
    return jsonify(booking)


@app.route("/start-voice-call", methods=["POST"])
def start_voice_call_route():
    data = request.get_json()

    first_name = data.get("first_name", "")
    last_name = data.get("last_name", "")
    dob = data.get("dob", "")
    phone = data.get("phone", "")
    reason = data.get("reason", "")
    matched_doctor = data.get("matched_doctor", "")
    specialty = data.get("specialty", "")
    offered_slots = data.get("offered_slots", [])
    chat_history = data.get("chat_history", [])

    history_text = "\n".join(
        [f'{msg.get("role", "")}: {msg.get("content", "")}' for msg in chat_history[-6:]]
    )

    slots_text = ", ".join(offered_slots) if offered_slots else "No slots currently offered"

    prompt = f"""
You are Kyron Medical’s voice scheduling assistant.
You are continuing a conversation that started on the website chat.

Patient:
- Name: {first_name} {last_name}
- DOB: {dob}
- Phone: {phone}
- Reason for visit: {reason}
- Matched provider: {matched_doctor}
- Specialty: {specialty}
- Offered appointment slots: {slots_text}

Recent chat history:
{history_text}

Rules:
- Continue the scheduling conversation naturally.
- Help the patient choose a slot or answer admin questions.
- Do not provide medical advice, diagnosis, or treatment recommendations.
- If asked for medical advice, say:
  "I'm not a clinician, but I can help schedule an appointment or connect you with the office."
- If the patient describes an emergency, tell them to call 911 or seek immediate care.
"""

    try:
        result = start_voice_call(phone, prompt)
        return jsonify({
            "success": True,
            "message": "Voice call started",
            "provider_response": result
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


if __name__ == "__main__":
    app.run(debug=True)