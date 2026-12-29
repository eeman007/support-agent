import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq, AuthenticationError

env_file = Path(__file__).with_name(".env")
load_dotenv(env_file, override=True, encoding="utf-8-sig")

api_key = os.getenv("GROQ_API_KEY", "").strip()
model = os.getenv("GROQ_MODEL", "").strip()

print(".env found:", env_file.exists())
print("Key starts with:", api_key[:4])
print("Key length:", len(api_key))
print("Model:", model)

if not api_key or not model:
    print("Error: check GROQ_API_KEY and GROQ_MODEL in .env")
else:
    try:
        client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "Say hello"}],
        )
        print("Reply:", response.choices[0].message.content)
    except AuthenticationError:
        print("Error: Groq rejected this API key.")