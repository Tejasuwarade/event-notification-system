import queue

EMAIL_QUEUE = queue.Queue()
SMS_QUEUE = queue.Queue()
PUSH_QUEUE = queue.Queue()

QUEUE_MAP = {
    "EMAIL": EMAIL_QUEUE,
    "SMS": SMS_QUEUE,
    "PUSH": PUSH_QUEUE,
}


def get_queue_for_event_type(event_type: str):
    try:
        return QUEUE_MAP[event_type]
    except KeyError:
        raise ValueError(f"Unsupported event type: {event_type}")
