def queue_name(consumer: str, event: str) -> str:
    return f"{consumer}.{event}.queue"
