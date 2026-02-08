import pytest
from rest_framework.test import APIClient
from core.models import Event


@pytest.mark.django_db
def test_valid_event_is_created_and_queued():
    client = APIClient()

    payload = {
        "eventType": "EMAIL",
        "payload": {
            "recipient": "user@example.com",
            "message": "Welcome"
        },
        "callbackUrl": "http://example.com/callback"
    }

    response = client.post("/api/events", payload, format="json")

    assert response.status_code == 202
    assert Event.objects.count() == 1
