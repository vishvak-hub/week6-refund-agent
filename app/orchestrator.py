import asyncio
import time
from app.specialists import order_status_agent, general_info_agent


def aggregate(results):
    """Merge independent sub-agent results into ONE customer-facing answer."""
    return ("Here is everything you asked about:\n"
            "  - Order update: " + results["order"] + "\n"
            "  - Policy info:  " + results["policy"])


async def orchestrate(order_id, question, parallel=True):
    start = time.perf_counter()
    order_text = "status of order " + str(order_id)
    if parallel:
        order, policy = await asyncio.gather(
            order_status_agent(order_text),
            general_info_agent(question),
        )
    else:
        order = await order_status_agent(order_text)
        policy = await general_info_agent(question)
    elapsed = time.perf_counter() - start
    return aggregate({"order": order, "policy": policy}), elapsed
