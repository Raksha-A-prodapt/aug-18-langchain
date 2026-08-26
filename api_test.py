import os
import requests
from dotenv import load_dotenv

load_dotenv()

GATEWAY_URL = os.getenv("learner_gateway_url").rstrip("/")
LEARNER_KEY = os.getenv("learner_gateway_key")

headers = {
    "Authorization": f"Bearer {LEARNER_KEY}",
    "Content-Type": "application/json",
}


# -----------------------------
# Health
# -----------------------------

health = requests.get(
    f"{GATEWAY_URL}/v1/health",
    timeout=15
)

print("HEALTH:", health.status_code)
print(health.text)


# -----------------------------
# Chat
# -----------------------------

chat = requests.post(
    f"{GATEWAY_URL}/v1/chat/completions",
    headers=headers,
    json={
        "messages": [
            {
                "role": "user",
                "content": "Say hello in one short sentence."
            }
        ]
    },
    timeout=30,
)

print("\nCHAT STATUS:", chat.status_code)
print(chat.text)