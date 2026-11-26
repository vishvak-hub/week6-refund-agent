from fastapi.testclient import TestClient
from app.main import app
from app.audit import print_trail

client = TestClient(app)
TASK = "Customer 5 asks for a refund for order 1042"


def start():
    body = client.post("/runs", json={"user_id": "user1", "message": TASK}).json()
    print("Run started:", body)
    return body


print("=== Scenario 1: APPROVE ===")
b1 = start()
print("GET /pending-actions:", client.get("/pending-actions").json())
r = client.post("/pending-actions/" + str(b1["pending_id"]) + "/approve")
print("After approve:", r.json())
print_trail(b1["run_id"])

print("\n=== Scenario 2: REJECT ===")
b2 = start()
r = client.post("/pending-actions/" + str(b2["pending_id"]) + "/reject")
print("After reject:", r.json())
print_trail(b2["run_id"])

print("\n=== Deciding twice is blocked ===")
r = client.post("/pending-actions/" + str(b1["pending_id"]) + "/approve")
print(r.status_code, r.json())