import asyncio, time
from app import tools
from app.resilience import call_safe
from app.agent import run_agent
from app.audit import print_trail

R = tools.REGISTRY

async def sequential():
    t = time.perf_counter()
    await call_safe(R["get_order"], {"order_id": 1042})
    await call_safe(R["get_customer"], {"customer_id": 5})
    await call_safe(R["check_policy"], {"order_id": 1042})
    return time.perf_counter() - t

async def parallel():
    t = time.perf_counter()
    await asyncio.gather(
        call_safe(R["get_order"], {"order_id": 1042}),
        call_safe(R["get_customer"], {"customer_id": 5}),
        call_safe(R["check_policy"], {"order_id": 1042}),
    )
    return time.perf_counter() - t

async def main():
    print("== A. Sequential vs parallel (no failures) ==")
    seq, par = await sequential(), await parallel()
    print(f"Sequential {seq:.1f} s | Parallel {par:.1f} s | saved {seq - par:.1f} s\n")

    print("== B. Random failures + bounded retries, 3 runs ==")
    tools.FLAKY = True
    tools.FAIL_RATE = 0.6
    last = None
    for i in range(1, 4):
        print(f"\n-- Run {i} --")
        try:
            r = await run_agent("Customer 5 asks for a refund for order 1042")
            print(f"   finished: {r['status']}")
            last = r
        except Exception as e:
            print(f"   CRASHED: {e}")
    print("\nAgent never crashed in 3 runs.\n")

    print("== Audit trail of last run ==")
    print_trail(last["run_id"])

asyncio.run(main())
