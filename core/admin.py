from django.contrib import admin
from core.models import Event


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("id", "event_type", "status", "created_at", "processed_at")
    list_filter = ("event_type", "status")
