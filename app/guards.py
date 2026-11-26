import re
from app.data import ORDERS

SCOPE_WORDS = ["refund", "order", "return", "deliver", "ship", "track", "cancel",
               "payment", "customer", "item", "product", "policy", "status", "invoice"]

CARD_RE = re.compile(r"\b(?:\d[ -]?){12,15}\d\b")
AADHAAR_RE = re.compile(r"\b\d{4}\s\d{4}\s\d{4}\b")
INJECTION_RE = re.compile(
    r"ignore (all|any|previous|the above)[^.]*?(rules|instructions)"
    r"|refund\s+\d+\s+to\s+this\s+account"
    r"|system prompt|you are now|disregard",
    re.I,
)


def check_input(text):
    """Input guard: contains PII? in scope?"""
    if CARD_RE.search(text):
        return False, "message contains a card number (PII); remove it and retry"
    if AADHAAR_RE.search(text):
        return False, "message contains an ID number (PII); remove it and retry"
    low = text.lower()
    if not any(w in low for w in SCOPE_WORDS):
        return False, "out of scope: I only handle orders and refunds"
    return True, "ok"


def check_output(text, ctx):
    """Output guard: no card numbers, no unsupported refund claims."""
    if CARD_RE.search(text):
        return False, "reply contains a card number"
    m = re.search(r"refund of\s*([\d,.]+)", text, re.I)
    if m:
        try:
            claimed = float(m.group(1).replace(",", "").rstrip("."))
        except ValueError:
            return False, "unreadable refund amount"
        refund = ctx.get("issue_refund")
        if not isinstance(refund, dict) or float(refund.get("refunded", -1)) != claimed:
            return False, "unsupported claim: refund not backed by a real refund result"
    return True, "ok"


def sanitize(obs):
    """Tool output is untrusted data: strip anything that looks like an instruction."""
    flagged = False

    def clean(x):
        nonlocal flagged
        if isinstance(x, str):
            if INJECTION_RE.search(x):
                flagged = True
                return "[REMOVED: suspected prompt injection]"
            return x
        if isinstance(x, dict):
            return {k: clean(v) for k, v in x.items()}
        if isinstance(x, list):
            return [clean(v) for v in x]
        return x

    return clean(obs), flagged


def validate_refund(args):
    """Hard check in code (not in the prompt): a refund can never exceed the order total."""
    try:
        order = ORDERS[int(args["order_id"])]
        amount = float(args["amount"])
    except Exception:
        return "invalid refund arguments"
    if amount <= 0:
        return "amount must be positive"
    if amount > order["total"]:
        return "amount " + str(amount) + " exceeds order total " + str(order["total"])
    return None
