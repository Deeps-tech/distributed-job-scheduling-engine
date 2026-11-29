import time


def execute_task(task_type: str, payload: dict) -> dict:
    # Task handlers are intentionally allow-listed. Never execute arbitrary user code.
    if task_type == "echo":
        return {"echo": payload}
    if task_type == "sum":
        values = payload.get("values", [])
        if not isinstance(values, list) or not all(isinstance(v, (int, float)) for v in values):
            raise ValueError("payload.values must be a numeric list")
        return {"sum": sum(values)}
    if task_type == "uppercase":
        text = payload.get("text", "")
        if not isinstance(text, str):
            raise ValueError("payload.text must be a string")
        return {"text": text.upper()}
    if task_type == "sleep":
        seconds = min(max(float(payload.get("seconds", 1)), 0), 20)
        time.sleep(seconds)
        return {"slept_seconds": seconds}
    raise ValueError(f"Unsupported task type: {task_type}")
