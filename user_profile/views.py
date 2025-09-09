from rest_framework import viewsets, permissions

from school_project.permissions import IsTenantMember
from .models import Profile
from .serializers import UserProfileSerializer


class UserProfileViewSet(viewsets.ModelViewSet):
    """
    API endpoint for creating and managing user profiles within a tenant.
    Only accessible by authenticated admins of the current tenant.
    """
    queryset = Profile.objects.all()
    serializer_class = UserProfileSerializer
    permission_classes = [IsTenantMember, permissions.IsAdminUser]
