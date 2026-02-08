import requests


def send_callback(event):
    processed_at = (
        event.processed_at.isoformat() if event.processed_at else None
    )
    payload = {
        "eventId": str(event.id),
        "eventType": event.event_type,
        "status": event.status,
        "processedAt": processed_at,
    }

    if event.error_message:
        payload["errorMessage"] = event.error_message

    try:
        requests.post(event.callback_url, json=payload, timeout=3)
    except Exception:
        # In production → log this
        pass
