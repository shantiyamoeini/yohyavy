import os
import requests
from dotenv import load_dotenv

load_dotenv()

ACCOUNT_ID = os.getenv("CF_ACCOUNT_ID")
API_TOKEN = os.getenv("CF_API_TOKEN")

url = f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/run/@cf/meta/llama-3.2-3b-instruct"

headers = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json"
}

data = {
    "messages": [
        {"role": "user", "content": "سلام! خودت را به فارسی معرفی کن."}
    ]
}

response = requests.post(
    url,
    headers=headers,
    json=data,
    timeout=120
)

print("Status:", response.status_code)
print(response.text)