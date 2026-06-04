from rest_framework import viewsets, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from drf_spectacular.utils import extend_schema

from .models import CompanyProfile, Project, FundingOpportunity
from .serializers import CompanyProfileSerializer, ProjectSerializer, FundingOpportunitySerializer, AIChatbotSerializer
from .ai_service import RCGAAlIntegrationService

class CompanyProfileViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CompanyProfile.objects.all()
    serializer_class = CompanyProfileSerializer
    permission_classes = [AllowAny]
    lookup_field = 'section'

class ProjectViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Project.objects.filter(status='ongoing')
    serializer_class = ProjectSerializer
    permission_classes = [AllowAny]

class FundingOpportunityViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = FundingOpportunity.objects.all()
    serializer_class = FundingOpportunitySerializer

class AIChatbotView(APIView):
    permission_classes = [AllowAny]
    ai_service = RCGAAlIntegrationService()

    @extend_schema(request=AIChatbotSerializer, responses={200: dict})
    def post(self, request):
        serializer = AIChatbotSerializer(data=request.data)
        if serializer.is_valid():
            user_prompt = serializer.validated_data['prompt']
            ai_response = self.ai_service.ask_chatbot(user_prompt)
            return Response({"response": ai_response}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)