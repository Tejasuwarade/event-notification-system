import pytest
from unittest.mock import patch

from core.models import Event
from core.processors import process_event
from core.enums import EventStatus


@pytest.mark.django_db
@patch("core.processors.time.sleep", return_value=None)
@patch("core.processors.random.random", return_value=0.9)
def test_event_processing_success(mock_random, mock_sleep):
    event = Event.objects.create(
        event_type="EMAIL",
        payload={"msg": "hello"},
        callback_url="http://example.com"
    )

    process_event(event.id, "EMAIL")

    event.refresh_from_db()
    assert event.status == EventStatus.COMPLETED
    assert event.processed_at is not None


@pytest.mark.django_db
@patch("core.processors.time.sleep", return_value=None)
@patch("core.processors.random.random", return_value=0.05)
def test_event_processing_failure(mock_random, mock_sleep):
    event = Event.objects.create(
        event_type="EMAIL",
        payload={"msg": "hello"},
        callback_url="http://example.com"
    )

    process_event(event.id, "EMAIL")

    event.refresh_from_db()
    assert event.status == EventStatus.FAILED
    assert event.error_message is not None
