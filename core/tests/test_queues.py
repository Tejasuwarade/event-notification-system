import pytest
from core.queues import get_queue_for_event_type, EMAIL_QUEUE, SMS_QUEUE, PUSH_QUEUE


def test_queue_routing():
    assert get_queue_for_event_type("EMAIL") is EMAIL_QUEUE
    assert get_queue_for_event_type("SMS") is SMS_QUEUE
    assert get_queue_for_event_type("PUSH") is PUSH_QUEUE


def test_invalid_event_type():
    with pytest.raises(ValueError):
        get_queue_for_event_type("FAX")
