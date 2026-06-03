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
