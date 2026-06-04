from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """Faqat Admin rolga ruxsat."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_admin)


class IsResearcher(BasePermission):
    """Researcher yoki Admin rolga ruxsat."""
    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.role in ('researcher', 'admin')
        )


class IsOwnerOrAdmin(BasePermission):
    """
    Faqat ob'ekt egasi yoki Admin o'zgartira oladi.
    View da has_object_permission ishlatiladi.
    """
    def has_object_permission(self, request, view, obj):
        if request.user.is_admin:
            return True
        # Ob'ektda author_id yoki user maydoni bor bo'lsa
        owner = getattr(obj, 'author', None) or getattr(obj, 'user', None)
        return owner == request.user
class HasGranularPermission(BasePermission):
    """
    Granular RBAC — view da required_permission atributi bo'lishi kerak.
    """

    PERMISSIONS_MATRIX = {
        'can_publish_document': ['researcher', 'university'],
        'can_manage_events': ['researcher', 'ministry', 'admin'],
        'can_approve_content': ['admin'],
        'can_manage_funding': ['admin', 'ministry', 'development_partner'],
    }

    def has_permission(self, request, view):
        if getattr(view, 'swagger_fake_view', False):
            return True

        if not request.user or not request.user.is_authenticated:
            return False

        if request.user.role == 'admin':
            return True

        required_permission = getattr(view, 'required_permission', None)

        if required_permission in self.PERMISSIONS_MATRIX:
            return request.user.role in self.PERMISSIONS_MATRIX[required_permission]

        return True