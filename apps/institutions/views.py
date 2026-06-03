from rest_framework import generics, filters, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend

from apps.users.permissions import IsAdmin
from .models import Country, Institution, InstitutionMember
from .serializers import (
    CountrySerializer,
    InstitutionListSerializer,
    InstitutionDetailSerializer,
    InstitutionCreateUpdateSerializer,
    InstitutionMemberSerializer,
    AddMemberSerializer,
)


# ─── Country ─────────────────────────────────────────────────────────────────

class CountryListView(generics.ListCreateAPIView):
    """
    GET  /api/v1/institutions/countries/   → barcha davlatlar
    POST /api/v1/institutions/countries/   → yangi davlat (Admin)
    """
    queryset         = Country.objects.all()
    serializer_class = CountrySerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAdmin()]
        return [AllowAny()]


# ─── Institution ─────────────────────────────────────────────────────────────

class InstitutionListView(generics.ListAPIView):
    """
    GET /api/v1/institutions/
    Barcha aktiv institutlar. Filter, search, ordering bor.

    Query params:
      ?search=tashkent         → nom bo'yicha qidirish
      ?country=<id>            → davlat bo'yicha
      ?institution_type=university
      ?is_featured=true        → bosh sahifa uchun
    """
    serializer_class  = InstitutionListSerializer
    permission_classes = [AllowAny]
    filter_backends   = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields  = ['country', 'institution_type', 'is_featured']
    search_fields     = ['short_name', 'name', 'city']
    ordering_fields   = ['short_name', 'created_at']
    ordering          = ['short_name']

    def get_queryset(self):
        return Institution.objects.filter(is_active=True).select_related('country')


class InstitutionDetailView(generics.RetrieveAPIView):
    """GET /api/v1/institutions/{id}/"""
    serializer_class  = InstitutionDetailSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Institution.objects.filter(is_active=True).select_related('country')


class InstitutionMembersView(generics.ListAPIView):
    """
    GET /api/v1/institutions/{id}/members/
    Institution a'zolari ro'yxati.
    """
    serializer_class  = InstitutionMemberSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return InstitutionMember.objects.filter(
            institution_id=self.kwargs['pk'],
            is_active=True
        ).select_related('user')


# ─── Admin Views ─────────────────────────────────────────────────────────────

class AdminInstitutionListView(generics.ListCreateAPIView):
    """
    GET  /api/v1/institutions/admin/   → hammasi (Admin)
    POST /api/v1/institutions/admin/   → yangi institution
    """
    permission_classes = [IsAdmin]
    filter_backends    = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields   = ['is_active', 'institution_type', 'country']
    search_fields      = ['short_name', 'name']

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return InstitutionCreateUpdateSerializer
        return InstitutionListSerializer

    def get_queryset(self):
        return Institution.objects.all().select_related('country')


class AdminInstitutionDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET/PATCH/DELETE /api/v1/institutions/admin/{id}/
    """
    permission_classes = [IsAdmin]
    queryset           = Institution.objects.all()

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return InstitutionCreateUpdateSerializer
        return InstitutionDetailSerializer


class AdminAddMemberView(APIView):
    """
    POST   /api/v1/institutions/admin/{id}/members/   → a'zo qo'shish
    DELETE /api/v1/institutions/admin/{id}/members/{user_id}/ → a'zoni o'chirish
    """
    permission_classes = [IsAdmin]

    def post(self, request, pk):
        institution = Institution.objects.filter(pk=pk).first()
        if not institution:
            return Response({'error': 'Institution topilmadi.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = AddMemberSerializer(
            data=request.data,
            context={'institution': institution}
        )
        serializer.is_valid(raise_exception=True)
        member = serializer.save()
        return Response(InstitutionMemberSerializer(member).data, status=status.HTTP_201_CREATED)

    def delete(self, request, pk, user_id):
        deleted, _ = InstitutionMember.objects.filter(
            institution_id=pk,
            user_id=user_id
        ).delete()
        if not deleted:
            return Response({'error': 'A\'zo topilmadi.'}, status=status.HTTP_404_NOT_FOUND)
        return Response({'message': 'A\'zo o\'chirildi.'})
