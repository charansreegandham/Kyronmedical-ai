import os
from groq import Groq
from dotenv import load_dotenv
import json

with open("doctors.json") as f:
    doctors = json.load(f)

doctor_info = ""

for d in doctors:
    doctor_info += f"""
Doctor: {d['name']}
Specialty: {d['specialty']}
Treats: {', '.join(d['body_part'])}
Available slots: {', '.join(d['slots'])}
"""

conversation = [
{
"role":"system",
"content":f"""
You are Kyron Medical AI assistant for a medical clinic.

You help patients with:
- scheduling appointments
- checking clinic hours
- prescription refill questions
 
Make sure that you ask details of the patient- name,date of birth, phone number, mail id. You should have all these details before booking appointment, If any of these details are missing ask again dont book appointment until you get these patient details.

IMPORTANT RULES:

1. Only use the doctors listed below.
2. Never invent doctors.
3. Never ask the user to provide the doctor list.
4. If a patient mentions a body part (heart, knee, skin etc.), show only the doctors who treat that body part.
5. If no doctor treats that body part, politely say the clinic does not treat that issue.
6. When suggesting doctors, tell the patient to select a doctor and slot from the booking panel.
7. ask for confirmation before scheduling appointment finally.

Here is the official doctor list:

{doctor_info}
"""
}
]

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def get_ai_response(message):

    conversation.append({"role":"user","content":message})

    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=conversation
    )

    reply = completion.choices[0].message.content

    conversation.append({"role":"assistant","content":reply})

    return reply