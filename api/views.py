from rest_framework.views import APIView
from rest_framework.response import Response

from rest_framework import status

from api.serializers import EventCreateSerializer
from core.models import Event
from core.queues import get_queue_for_event_type
from core.processors import shutdown_event


class HealthView(APIView):
    """
    Health check endpoint
    """
    def get(self, request):
        return Response({"status": "ok"})


class EventCreateView(APIView):
    def post(self, request):

        if shutdown_event.is_set():
            return Response(
                {"message": "System is shutting down. Try later."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        serializer = EventCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        event_type = serializer.validated_data["eventType"]
        payload = serializer.validated_data["payload"]
        callback_url = serializer.validated_data["callbackUrl"]

        # 1️⃣ Persist event
        event = Event.objects.create(
            event_type=event_type,
            payload=payload,
            callback_url=callback_url,
        )

        # 2️⃣ Push to correct queue
        queue = get_queue_for_event_type(event_type)
        queue.put(event.id)

        # 3️⃣ Respond immediately (async processing later)
        return Response(
            {
                "eventId": str(event.id),
                "message": "Event accepted for processing"
            },
            status=status.HTTP_202_ACCEPTED,
        )
