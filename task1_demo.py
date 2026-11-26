import asyncio
from app.agent import run_agent
from app.audit import print_trail

result = asyncio.run(run_agent("Customer 5 asks for a refund for order 1042"))
print("RESULT:", result, "\n")
print_trail(result["run_id"])
