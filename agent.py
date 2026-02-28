import json
import os
import sys
from urllib.request import urlopen, Request

def chat(messages, base_url, model, api_key):
    url = f"{base_url}/chat/completions"
    payload = {
        "model": model,
        "messages": messages,
    }
    body = json.dumps(payload).encode("utf-8")
    headers={
        "Authorization": f"Bearer {api_key}", 
        "Content-Type": "application/json"
    }
    req = Request(url, data=body, headers=headers, method="POST")
    resp = urlopen(req)
    body = json.loads(resp.read().decode("utf-8"))
    #return body["choices"][0]["message"]["content"]
    return body

# Load .env file
with open(".env") as f:
    for line in f:
        if "=" in line:
            key, value = line.strip().split("=", 1)
            value = value.strip()
            if value and not value.startswith("#"):
                os.environ[key.strip()] = value

API_KEY = os.environ.get("OPENAI_API_KEY")
if not API_KEY:
    print("Missing OPENAI_API_KEY in .env file", file=sys.stderr)
    exit(1)

BASE_URL = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
MODEL = os.environ.get("MODEL_NAME", "gpt-4o")
SYSTEM_PROMPT = f"You are Brok a coding assistant, who use tools proactively and have a helpful behavior. You are currently in the directory {os.getcwd()}."

def main():
    messages = []
    messages.append({
        "role": "system", 
        "content": SYSTEM_PROMPT,
    })

    while True:
        try:
            user_input = input("> ")
        except (EOFError, KeyboardInterrupt):
            break

        messages.append({"role": "user", "content": user_input})

        response = chat(messages, BASE_URL, MODEL, API_KEY)
        agent_message = response["choices"][0]["message"]
        messages.append({
            "role": agent_message["role"], 
            "content": agent_message["content"],
        })
        
        print(f"agent: {agent_message["content"]}")


main()
