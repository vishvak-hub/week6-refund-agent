import time
from collections import defaultdict

WINDOW = 3600   # one hour
LIMIT = 5
_calls = defaultdict(list)


def allow(user_id):
    now = time.time()
    _calls[user_id] = [t for t in _calls[user_id] if now - t < WINDOW]
    if len(_calls[user_id]) >= LIMIT:
        return False
    _calls[user_id].append(now)
    return True
