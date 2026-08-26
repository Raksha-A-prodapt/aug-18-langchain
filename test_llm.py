import os
import requests
from dotenv import load_dotenv

load_dotenv()

GATEWAY_URL = os.getenv("learner_gateway_url", "").rstrip("/")
LEARNER_KEY = os.getenv("learner_gateway_key", "")

print("Gateway URL:", GATEWAY_URL)
print("Key loaded:", bool(LEARNER_KEY))

if not GATEWAY_URL or not LEARNER_KEY:
    raise RuntimeError(
        "Missing learner_gateway_url or learner_gateway_key. "
        "Create a .env file next to this notebook with:\n"
        "learner_gateway_url=https://keygateway1.arshnivlabs.com\n"
        "learner_gateway_key=<your lab key>"
    )

headers = {
    "Authorization": f"Bearer {LEARNER_KEY}",
    "Content-Type": "application/json",
}

# Health check
resp = requests.get(f"{GATEWAY_URL}/v1/health", headers=headers, timeout=15)
print("Health status:", resp.status_code)
print(resp.text[:300])
# Chat — do NOT send "model", the gateway forces gpt-4o-mini
chat = requests.post(
    f"{GATEWAY_URL}/v1/chat/completions",
    headers=headers,
    json={"messages": [{"role": "user", "content": "Say hello in one short sentence."}]},
    timeout=30,
)
print("Chat status:", chat.status_code)
if chat.status_code == 200:
    print("Reply:", chat.json()["choices"][0]["message"]["content"])
else:
    print("Body:", chat.text[:500])
