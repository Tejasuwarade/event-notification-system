from django.urls import path
from api.views import EventCreateView, HealthView

urlpatterns = [
    path("health/", HealthView.as_view()),
    path("events", EventCreateView.as_view()),
]
