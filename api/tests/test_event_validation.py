import pytest
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_invalid_event_type_returns_400():
    client = APIClient()

    response = client.post("/api/events", {
        "eventType": "FAX",
        "payload": {"msg": "hi"},
        "callbackUrl": "http://example.com"
    }, format="json")

    assert response.status_code == 400


@pytest.mark.django_db
def test_missing_payload_returns_400():
    client = APIClient()

    response = client.post("/api/events", {
        "eventType": "EMAIL",
        "callbackUrl": "http://example.com"
    }, format="json")

    assert response.status_code == 400
