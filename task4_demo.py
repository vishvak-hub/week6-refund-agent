import asyncio
from app.router import route
from app.specialists import handle
from app.orchestrator import orchestrate

TESTS = [
    ("I want my money back for order 1042", "refund"),
    ("Please refund order 1042, the headphones are damaged", "refund"),
    ("Customer 5 asks for a refund for order 1042", "refund"),
    ("Where is my order 1043?", "order_status"),
    ("What is the status of order 1042?", "order_status"),
    ("Has order 1044 been delivered yet?", "order_status"),
    ("What is your return policy?", "general_info"),
    ("How long does shipping take?", "general_info"),
    ("What are your customer support hours?", "general_info"),
]


async def main():
    print("=== 1. Router accuracy (9 requests) ===")
    correct = 0
    for text, expected in TESTS:
        got = await route(text)
        ok = got == expected
        correct += 1 if ok else 0
        print(("OK   " if ok else "MISS ") + got.ljust(13) + "| " + text)
    print("Routing accuracy " + str(correct) + "/" + str(len(TESTS)))

    print("\n=== 2. Router -> specialist, end to end ===")
    for text in ["Customer 5 asks for a refund for order 1042",
                 "Where is my order 1043?",
                 "What is your return policy?"]:
        label, reply = await handle(text)
        print("[" + label + "] " + reply)

    print("\n=== 3. Two independent sub-agents: sequential vs parallel ===")
    q = "What is your return policy?"
    _, seq = await orchestrate(1042, q, parallel=False)
    answer, par = await orchestrate(1042, q, parallel=True)
    print("Sequential " + format(seq, ".1f") + " s | Parallel " + format(par, ".1f") + " s")
    print("\nAggregated answer:\n" + answer)


asyncio.run(main())
