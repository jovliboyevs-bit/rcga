from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CompanyProfileViewSet, ProjectViewSet, FundingOpportunityViewSet, AIChatbotView

router = DefaultRouter()
router.register(r'profile', CompanyProfileViewSet, basename='company-profile')
router.register(r'projects', ProjectViewSet, basename='projects')
router.register(r'funding', FundingOpportunityViewSet, basename='funding')

urlpatterns = [
    path('', include(router.urls)),
    path('ai-chatbot/', AIChatbotView.as_view(), name='ai-chatbot'),
]