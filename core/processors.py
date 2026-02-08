import time
import random
from threading import Thread, Event as ThreadEvent
from django.utils.timezone import now

from core.models import Event
from core.enums import EventStatus
from core.callbacks import send_callback

# Graceful shutdown flag
shutdown_event = ThreadEvent()

PROCESSING_TIME = {
    "EMAIL": 5,
    "SMS": 3,
    "PUSH": 2,
}


def process_event(event_id: str, event_type: str):
    try:
        event = Event.objects.get(id=event_id)
    except Event.DoesNotExist:
        # Event was deleted or never existed, skip processing
        return

    try:
        # Simulate processing time
        time.sleep(PROCESSING_TIME[event_type])

        # Simulate random failure (10%)
        if random.random() < 0.1:
            raise Exception("Simulated processing failure")

        event.status = EventStatus.COMPLETED

    except Exception as exc:
        event.status = EventStatus.FAILED
        event.error_message = str(exc)

    finally:
        event.processed_at = now()
        event.save()

        # Trigger callback
        send_callback(event)


def worker(queue, event_type: str):
    while not shutdown_event.is_set() or not queue.empty():
        try:
            event_id = queue.get(timeout=1)
        except Exception:
            continue

        process_event(event_id, event_type)
        queue.task_done()


def start_workers():
    from core.queues import EMAIL_QUEUE, SMS_QUEUE, PUSH_QUEUE

    Thread(target=worker, args=(EMAIL_QUEUE, "EMAIL"), daemon=True).start()
    Thread(target=worker, args=(SMS_QUEUE, "SMS"), daemon=True).start()
    Thread(target=worker, args=(PUSH_QUEUE, "PUSH"), daemon=True).start()
