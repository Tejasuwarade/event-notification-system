from rest_framework import serializers
from core.enums import EventType


class EventCreateSerializer(serializers.Serializer):
    eventType = serializers.ChoiceField(
        choices=[e.value for e in EventType]
    )
    payload = serializers.JSONField()
    callbackUrl = serializers.URLField()

    def validate_payload(self, payload):
        if not payload:
            raise serializers.ValidationError("Payload cannot be empty")
        return payload
