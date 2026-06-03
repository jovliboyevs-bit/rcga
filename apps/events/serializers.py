from rest_framework import serializers
from .models import Event, EventRegistration


class EventListSerializer(serializers.ModelSerializer):
    registered_count = serializers.IntegerField(read_only=True)
    is_full = serializers.BooleanField(read_only=True)

    class Meta:
        model  = Event
        fields = [
            'id', 'title', 'event_type', 'event_date', 'end_date',
            'is_online', 'location', 'max_participants',
            'registered_count', 'is_full', 'is_published'
        ]


class EventDetailSerializer(serializers.ModelSerializer):
    registered_count = serializers.IntegerField(read_only=True)
    is_full = serializers.BooleanField(read_only=True)
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)

    class Meta:
        model  = Event
        fields = '__all__'


class EventCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Event
        fields = [
            'title', 'description', 'event_type', 'event_date', 'end_date',
            'is_online', 'online_link', 'location', 'max_participants', 'is_published'
        ]

    def validate_title(self, value):
        if not isinstance(value, dict) or 'en' not in value:
            raise serializers.ValidationError("Title JSONB formatida: {'en': '...', 'ru': '...'}")
        return value

    def create(self, validated_data):
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


class EventRegistrationSerializer(serializers.ModelSerializer):
    user_name  = serializers.CharField(source='user.full_name', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    event_title = serializers.JSONField(source='event.title', read_only=True)

    class Meta:
        model  = EventRegistration
        fields = ['id', 'event', 'user_name', 'user_email', 'event_title', 'note', 'created_at']
        read_only_fields = ['id', 'created_at']
