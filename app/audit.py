import json, re
from datetime import datetime, timezone
from pathlib import Path

LOG_FILE = Path("audit.jsonl")
EMAIL = re.compile(r"([\w.+-])[\w.+-]*@([\w-]+\.[\w.-]+)")

def mask(text: str) -> str:
    return EMAIL.sub(r"\1***@\2", text)

def log_step(run_id, step, thought, action, action_input, observation, tokens):
    rec = {"run_id": run_id, "timestamp": datetime.now(timezone.utc).isoformat(),
           "step": step, "thought": thought, "action": action,
           "action_input": action_input, "observation": observation, "tokens": tokens}
    line = mask(json.dumps(rec, default=str))
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(line + "\n")

def print_trail(run_id):
    for line in LOG_FILE.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        if r["run_id"] != run_id:
            continue
        args = ", ".join(str(v) for v in (r["action_input"] or {}).values())
        print(f"Step {r['step']}: {r['action']}({args})")
        print(f"    thought: {r['thought']}")
        print(f"    result : {str(r['observation'])[:110]}  | tokens={r['tokens']}")