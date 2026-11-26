import asyncio
import random                       # NEW
from dataclasses import dataclass
from typing import Callable
from app.data import ORDERS, CUSTOMERS

LATENCY = 1.0                       # simulated API delay
FLAKY = False                       # NEW: the Task 2 demo switches this on
FAIL_RATE = 0.5                     # NEW: chance of failure when FLAKY is on

@dataclass
class Tool:
    name: str
    fn: Callable
    description: str
    schema: dict
    risk: str  # READ | WRITE | SEND | DELETE

REGISTRY: dict[str, Tool] = {}

def register(name, description, schema, risk):
    def deco(fn):
        REGISTRY[name] = Tool(name, fn, description, schema, risk)
        return fn
    return deco

@register("get_order", "Fetch order details", {"order_id": "int"}, "READ")
async def get_order(order_id: int):
    await asyncio.sleep(LATENCY)
    return ORDERS[order_id]

@register("get_customer", "Fetch customer details", {"customer_id": "int"}, "READ")
async def get_customer(customer_id: int):
    await asyncio.sleep(LATENCY)
    if FLAKY and random.random() < FAIL_RATE:
        raise TimeoutError("timeout")
    return CUSTOMERS[customer_id]

@register("check_policy", "Check refund eligibility (30 days, max 5000)", {"order_id": "int"}, "READ")
async def check_policy(order_id: int):
    await asyncio.sleep(LATENCY)
    o = ORDERS[order_id]
    ok = o["status"] == "delivered" and o["delivered_days_ago"] <= 30 and o["total"] <= 5000
    return {"eligible": ok, "reason": "within 30 days" if ok else "outside refund policy"}

@register("draft_email", "Draft (not send) an email to the customer",
          {"customer_id": "int", "text": "str"}, "WRITE")
async def draft_email(customer_id: int, text: str):
    c = CUSTOMERS[customer_id]
    return {"to": c["email"], "body": text, "status": "draft saved"}

@register("issue_refund", "Refund money to the customer", {"order_id": "int", "amount": "float"}, "DELETE")
async def issue_refund(order_id: int, amount: float):
    o = ORDERS[order_id]
    if amount > o["total"]:      # hard safety check in code, not only in the prompt
        raise ValueError(f"amount {amount} exceeds order total {o['total']}")
    return {"order_id": order_id, "refunded": amount, "status": "refund issued"}