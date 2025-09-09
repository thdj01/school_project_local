# In permissions/views.py

from django.contrib.auth.models import Group, Permission
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response

from roles.models import Role
from school_project.permissions import IsTenantMember, permission_required
from .serializers import (
    GroupSerializer, UserGroupAssignmentSerializer,
    PermissionAssignmentSerializer, SimplePermissionSerializer, SimpleRoleSerializer
)

@permission_required('group')
class GroupViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing groups within a tenant.
    """
    queryset = Group.objects.all()
    serializer_class = GroupSerializer  # Use the unified serializer
    permission_classes = [IsTenantMember]

    # Remove the problematic get_serializer_class method
    # The GroupSerializer handles both creation and listing properly

    @action(detail=True, methods=['post'], url_path='assign-users')
    def assign_users(self, request, pk=None):
        """Assign users to this group"""
        group = self.get_object()
        serializer = UserGroupAssignmentSerializer(
            data=request.data,
            context={'group': group}
        )
        if serializer.is_valid():
            memberships = serializer.save()
            return Response({
                'status': f'Assigned {len(memberships)} users to group {group.name}'
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'], url_path='assign-permissions',serializer_class=PermissionAssignmentSerializer)
    def assign_permissions(self, request, pk=None):
        """Assign permissions to this group"""
        group = self.get_object()
        serializer = PermissionAssignmentSerializer(
            data=request.data,
            context={'group': group}
        )
        if serializer.is_valid():
            serializer.save()
            return Response({
                'status': f'Updated permissions for group {group.name}'
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'])
    def members(self, request, pk=None):
        """Get all users in this group"""
        from .models import UserTenantMembership

        group = self.get_object()
        memberships = UserTenantMembership.objects.filter(group=group).select_related('user')

        # Return user info with membership details
        members_data = []
        for membership in memberships:
            user = membership.user
            members_data.append({
                'user_id': user.id,
                'email': user.email,
                'full_name': user.get_full_name(),
                'joined_group': membership.created_at if hasattr(membership, 'created_at') else None
            })

        return Response({
            'group_name': group.name,
            'member_count': len(members_data),
            'members': members_data
        })


# Keep these simple reference endpoints
class PermissionViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only endpoint for listing available permissions."""
    queryset = Permission.objects.all()
    serializer_class = SimplePermissionSerializer
    permission_classes = [IsTenantMember, permissions.IsAdminUser]


class RoleViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only endpoint for listing available system roles."""
    queryset = Role.objects.all()
    serializer_class = SimpleRoleSerializer
    permission_classes = [IsTenantMember, permissions.IsAdminUser]
