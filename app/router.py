import os
from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()
LABELS = ["refund", "order_status", "general_info"]

REFUND_WORDS = ["refund", "money back", "reimburse", "charged twice"]
STATUS_WORDS = ["where is", "status", "track", "delivered", "arrive", "when will"]


def keyword_route(text):
    low = text.lower()
    if any(w in low for w in REFUND_WORDS):
        return "refund"
    if any(w in low for w in STATUS_WORDS):
        return "order_status"
    return "general_info"


async def llm_route(text):
    client = AsyncOpenAI(api_key=os.getenv("LLM_API_KEY"), base_url=os.getenv("LLM_BASE_URL"))
    resp = await client.chat.completions.create(
        model=os.getenv("LLM_MODEL"), temperature=0,
        messages=[
            {"role": "system", "content":
                "Classify the customer request. Reply with exactly one word: "
                "refund, order_status, or general_info."},
            {"role": "user", "content": text},
        ])
    label = resp.choices[0].message.content.strip().lower()
    return label if label in LABELS else keyword_route(text)


async def route(text):
    if os.getenv("BRAIN", "mock") == "llm":
        try:
            return await llm_route(text)
        except Exception:
            return keyword_route(text)
    return keyword_route(text)
