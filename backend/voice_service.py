import os
import time
import jwt
import requests
from dotenv import load_dotenv

load_dotenv()

VAPI_ORG_ID = os.getenv("VAPI_ORG_ID")
VAPI_PRIVATE_KEY = os.getenv("VAPI_PRIVATE_KEY")
VAPI_PHONE_NUMBER_ID = os.getenv("VAPI_PHONE_NUMBER_ID")
VAPI_ASSISTANT_ID = os.getenv("VAPI_ASSISTANT_ID")

def generate_vapi_private_jwt():
    if not VAPI_ORG_ID:
        raise ValueError("VAPI_ORG_ID missing in .env")
    if not VAPI_PRIVATE_KEY:
        raise ValueError("VAPI_PRIVATE_KEY missing in .env")

    payload = {
        "orgId": VAPI_ORG_ID,
        "token": {
            "tag": "private"
        },
        "iat": int(time.time()),
        "exp": int(time.time()) + 3600
    }

    return jwt.encode(payload, VAPI_PRIVATE_KEY, algorithm="HS256")

def start_voice_call(phone, prompt=None):
    if not VAPI_PHONE_NUMBER_ID:
        raise ValueError("VAPI_PHONE_NUMBER_ID missing in .env")
    if not VAPI_ASSISTANT_ID:
        raise ValueError("VAPI_ASSISTANT_ID missing in .env")
    if not phone:
        raise ValueError("Patient phone number is required")

    bearer_token = generate_vapi_private_jwt()

    url = "https://api.vapi.ai/call"

    headers = {
        "Authorization": f"Bearer {bearer_token}",
        "Content-Type": "application/json"
    }

    payload = {
        "assistantId": VAPI_ASSISTANT_ID,
        "phoneNumberId": VAPI_PHONE_NUMBER_ID,
        "customer": {
            "number": phone
        }
    }

    response = requests.post(url, headers=headers, json=payload, timeout=30)

    print("STATUS:", response.status_code)
    print("RESPONSE:", response.text)

    response.raise_for_status()
    return response.json()