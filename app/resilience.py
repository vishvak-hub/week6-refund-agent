async def call_safe(tool, args, max_retries=2):
    """Run a tool. Never raises: failures come back as an ERROR string
    (an observation the model can read). At most max_retries retries."""
    last_error = ""
    for attempt in range(max_retries + 1):
        try:
            result = await tool.fn(**args)
            if attempt > 0:
                print("    " + tool.name + ": retry " + str(attempt) + " succeeded")
            return result
        except Exception as e:
            last_error = type(e).__name__ + ": " + str(e)
            if attempt < max_retries:
                print("    Tool failed: " + str(e) + " -> retry " + str(attempt + 1))
    return "ERROR: " + last_error + " (gave up after " + str(max_retries) + " retries)"
