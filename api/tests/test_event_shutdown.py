import pytest
import time
from rest_framework.test import APIClient
from core.processors import shutdown_event
from core.queues import EMAIL_QUEUE, SMS_QUEUE, PUSH_QUEUE


@pytest.mark.django_db
def test_api_rejects_new_events_during_shutdown():
    # Clear any existing events from queues
    while not EMAIL_QUEUE.empty():
        EMAIL_QUEUE.get()
    while not SMS_QUEUE.empty():
        SMS_QUEUE.get()
    while not PUSH_QUEUE.empty():
        PUSH_QUEUE.get()

    shutdown_event.set()

    client = APIClient()
    response = client.post("/api/events", {
        "eventType": "EMAIL",
        "payload": {"msg": "hi"},
        "callbackUrl": "http://example.com"
    }, format="json")

    assert response.status_code == 503

    # Wait a bit for any in-flight processing to complete
    time.sleep(0.5)

    shutdown_event.clear()
