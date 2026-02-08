import pytest
from unittest.mock import patch
from core.models import Event
from core.callbacks import send_callback


@pytest.mark.django_db
@patch("core.callbacks.requests.post")
def test_callback_is_sent(mock_post):
    from django.utils.timezone import now

    event = Event.objects.create(
        event_type="EMAIL",
        payload={"msg": "hello"},
        callback_url="http://example.com",
        status="COMPLETED",
        processed_at=now()
    )

    send_callback(event)

    mock_post.assert_called_once()
