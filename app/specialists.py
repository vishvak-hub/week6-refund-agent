import asyncio
import re
from app.agent import run_agent
from app.tools import REGISTRY
from app.resilience import call_safe
from app.router import route

FAQ = {
    "return": "Items can be returned within 30 days of delivery in original condition.",
    "shipping": "Standard shipping takes 3 to 5 business days.",
    "support": "Support is available Monday to Saturday, 9 AM to 6 PM IST.",
}


def find_order_id(text):
    m = re.search(r"\b(\d{4})\b", text)
    return int(m.group(1)) if m else None


async def refund_agent(text, user_id="demo"):
    result = await run_agent(text, user_id=user_id)
    if result["status"] == "waiting_approval":
        return "Refund request submitted, waiting for human approval (id " + str(result["pending_id"]) + ")."
    return str(result.get("answer", result["status"]))


async def order_status_agent(text):
    oid = find_order_id(text)
    if oid is None:
        return "Please tell me your order number."
    order = await call_safe(REGISTRY["get_order"], {"order_id": oid})
    if not isinstance(order, dict):
        return "I could not find order " + str(oid) + "."
    return ("Order " + str(oid) + " (" + order["item"] + ") is " + order["status"]
            + ", delivered " + str(order["delivered_days_ago"]) + " days ago.")


async def general_info_agent(text):
    await asyncio.sleep(1.0)   # simulates a knowledge-base lookup
    low = text.lower()
    for key, answer in FAQ.items():
        if key in low:
            return answer
    return "Please contact support for more help."


async def handle(text, user_id="demo"):
    label = await route(text)
    if label == "refund":
        reply = await refund_agent(text, user_id)
    elif label == "order_status":
        reply = await order_status_agent(text)
    else:
        reply = await general_info_agent(text)
    return label, reply
