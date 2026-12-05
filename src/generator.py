"""Step 8a (Answer generation): call the LLM through the Groq API."""
import os

from groq import Groq

from src.config import GROQ_MODEL, MAX_TOKENS, TEMPERATURE


def generate_answer(messages: list[dict]) -> str:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is missing. Copy .env.example to .env and add your key.")
    client = Groq(api_key=api_key)
    extra = {}
    if GROQ_MODEL.startswith("openai/gpt-oss"):
        extra["extra_body"] = {"reasoning_effort": "low"}  # short reasoning, faster answers
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
        **extra,
    )
    text = response.choices[0].message.content.strip()
    # Some answers use full-width brackets 【2】 for citations: turn them into [2] so the citation is recognized.
    return text.replace("【", "[").replace("】", "]")