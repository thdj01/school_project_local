# In permissions/serializers.py

from django.contrib.auth.models import Group, Permission
from rest_framework import serializers

from roles.models import Role
from .models import GroupRole, UserTenantMembership


class GroupSerializer(serializers.ModelSerializer):
    """
    Unified serializer for Group operations - handles both creation and listing.
    """
    # Write-only field for creation
    role_id = serializers.CharField(write_only=True, required=False,
                                    help_text="The ID of the system role to link to this group.")

    # Read-only fields for display
    linked_role = serializers.SerializerMethodField()
    member_count = serializers.SerializerMethodField()

    class Meta:
        model = Group
        fields = ['id', 'name', 'role_id', 'linked_role', 'member_count']
        # Only id should be read-only, name is required for creation
        read_only_fields = ['id']

    def get_linked_role(self, obj):
        """Return role information if group is linked to a role."""
        try:
            group_role = GroupRole.objects.get(group=obj)
            return {
                'id': group_role.role.id,
                'name': group_role.role.name,
                'display': group_role.role.get_name_display()
            }
        except GroupRole.DoesNotExist:
            return None

    def get_member_count(self, obj):
        """Return number of users in this group."""
        return UserTenantMembership.objects.filter(group=obj).count()

    def validate_role_id(self, value):
        if value and not Role.objects.filter(id=value).exists():
            raise serializers.ValidationError("A role with this ID does not exist.")
        return value

    def validate_name(self, value):
        # Check if group name already exists in current tenant
        if self.instance is None:  # Only check during creation
            if Group.objects.filter(name=value).exists():
                raise serializers.ValidationError("A group with this name already exists.")
        return value

    def create(self, validated_data):
        role_id = validated_data.pop('role_id', None)

        # Create the group
        group = Group.objects.create(**validated_data)

        # Optionally link to a role
        if role_id:
            role = Role.objects.get(id=role_id)
            GroupRole.objects.create(group=group, role=role)

        return group


# Simplified GroupRole serializer for direct GroupRole operations
class GroupRoleSerializer(serializers.ModelSerializer):
    """
    Serializer specifically for GroupRole model operations.
    """
    group_name = serializers.CharField(source='group.name', read_only=True)
    role_name = serializers.CharField(source='role.name', read_only=True)
    role_display = serializers.CharField(source='role.get_name_display', read_only=True)

    class Meta:
        model = GroupRole
        fields = ['id', 'group_name', 'role_name', 'role_display']


# Keep the action-specific serializers simple
class UserGroupAssignmentSerializer(serializers.Serializer):
    """Serializer for assigning users to groups."""
    user_ids = serializers.ListField(
        child=serializers.CharField(),
        help_text="List of user IDs to assign to the group."
    )

    def validate_user_ids(self, value):
        from users.models import CustomUser
        existing_users = CustomUser.objects.filter(id__in=value)
        if existing_users.count() != len(value):
            raise serializers.ValidationError("One or more user IDs are invalid.")
        return value

    def save(self):
        from users.models import CustomUser
        group = self.context['group']
        user_ids = self.validated_data['user_ids']
        users = CustomUser.objects.filter(id__in=user_ids)

        memberships = []
        for user in users:
            membership, created = UserTenantMembership.objects.get_or_create(
                user=user, group=group
            )
            memberships.append(membership)

        return memberships


class PermissionAssignmentSerializer(serializers.Serializer):
    """Serializer for assigning permissions to groups."""
    permission_ids = serializers.ListField(
        child=serializers.IntegerField(),
        help_text="List of permission IDs to assign to the group."
    )

    def validate_permission_ids(self, value):
        permission_count = Permission.objects.filter(id__in=value).count()
        if permission_count != len(value):
            raise serializers.ValidationError("One or more permission IDs are invalid.")
        return value

    def save(self):
        group = self.context['group']
        permission_ids = self.validated_data['permission_ids']
        permissions = Permission.objects.filter(id__in=permission_ids)
        group.permissions.set(permissions)
        return group


# Simple reference serializers
class SimplePermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ['id', 'name', 'codename']


class SimpleRoleSerializer(serializers.ModelSerializer):
    display_name = serializers.CharField(source='get_name_display', read_only=True)

    class Meta:
        model = Role
        fields = ['id', 'name', 'description', 'display_name']
