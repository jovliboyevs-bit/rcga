from django.contrib import admin
from .models import Event, EventRegistration

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'event_type', 'event_date', 'is_online', 'registered_count', 'is_published']
    list_filter  = ['event_type', 'is_online', 'is_published']

@admin.register(EventRegistration)
class EventRegistrationAdmin(admin.ModelAdmin):
    list_display = ['user', 'event', 'created_at']
