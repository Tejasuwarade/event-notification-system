import uuid
from django.db import models
from core.enums import EventType, EventStatus


class Event(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    event_type = models.CharField(
        max_length=10,
        choices=[(e.value, e.value) for e in EventType],
    )

    payload = models.JSONField()

    callback_url = models.URLField()

    status = models.CharField(
        max_length=10,
        default=EventStatus.PENDING,
        choices=[(s.value, s.value) for s in EventStatus],
    )

    error_message = models.TextField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["created_at"]  # FIFO guarantee

    def __str__(self):
        return f"{self.id} | {self.event_type} | {self.status}"
