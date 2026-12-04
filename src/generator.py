"""Step 8a (Answer generation): call the LLM through the Groq API."""
from groq import Groq

from src.config import GROQ_MODEL, MAX_TOKENS, TEMPERATURE


def generate_answer(messages: list[dict]) -> str:
    client = Groq()
    extra = {}
    if GROQ_MODEL.startswith("openai/gpt-oss"):
        extra["extra_body"] = {"reasoning_effort": "low"}  # raisonnement court, réponses plus rapides
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
        **extra,
    )
    return response.choices[0].message.content.strip()