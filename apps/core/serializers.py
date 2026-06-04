from rest_framework import serializers
from .models import CompanyProfile, Project, FundingOpportunity

class CompanyProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyProfile
        fields = '__all__'

class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = '__all__'

class FundingOpportunitySerializer(serializers.ModelSerializer):
    class Meta:
        model = FundingOpportunity
        fields = '__all__'

class AIChatbotSerializer(serializers.Serializer):
    prompt = serializers.CharField(required=True, help_text="AI boti uchun savolingiz")