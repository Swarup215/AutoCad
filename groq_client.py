import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

def get_client():
    key = os.getenv("GROQ_API_KEY")
    if not key:
        raise ValueError("GROQ_API_KEY not set in .env file")
    return OpenAI(base_url="https://api.groq.com/openai/v1", api_key=key)

def chat(messages: list, temperature=0.3, max_tokens=2000) -> str:
    client = get_client()
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens
    )
    return response.choices[0].message.content.strip()
