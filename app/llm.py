import os
import time

from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

# =========================
# MODEL
# =========================

MODEL = "models/gemma-4-26b-a4b-it"

# =========================
# LOAD API KEYS
# =========================

def load_api_keys():

    keys = []

    k = os.getenv("GEMINI_API_KEY")

    if k:
        keys.append(k)

    i = 1

    while True:

        k = os.getenv(f"GEMINI_API_KEY_{i}")

        if not k:
            break

        keys.append(k)

        i += 1

    return keys

API_KEYS = load_api_keys()

current_key_index = 0

print(f"[LLM] Loaded {len(API_KEYS)} API key(s)")

# =========================
# SYSTEM PROMPT
# =========================

system_instruction = """
You are a helpful assistant.

Answer in Indonesian.
Maximum 2-3 sentences.
"""

chat_config = types.GenerateContentConfig(
    system_instruction=system_instruction
)

# =========================
# CLIENT
# =========================

def make_client(key_index: int):

    return genai.Client(
        api_key=API_KEYS[key_index]
    )

def make_chat(client):

    return client.chats.create(
        model=MODEL,
        config=chat_config
    )

client = make_client(current_key_index)

chat = make_chat(client)

# =========================
# GENERATE RESPONSE
# =========================

def generate_response(prompt: str) -> str:

    global current_key_index
    global client
    global chat

    max_retries = len(API_KEYS)

    for attempt in range(max_retries):

        try:

            response = chat.send_message(prompt)

            return response.text.strip()

        except Exception as e:

            err = str(e)

            # rate limit
            if (
                "429" in err
                or
                "RESOURCE_EXHAUSTED" in err
            ):

                print(
                    f"[LLM] Key [{current_key_index}] rate limit"
                )

                current_key_index = (
                    current_key_index + 1
                ) % len(API_KEYS)

                client = make_client(
                    current_key_index
                )

                chat = make_chat(client)

                time.sleep(5)

            else:

                return f"[ERROR] {err}"

    return "[ERROR] Semua API key gagal"