from django.contrib.auth.models import Group
from django.db import transaction
from django.db.models import prefetch_related_objects
from rest_framework import serializers

from permissions.models import UserTenantMembership
from users.models import CustomUser
from .models import Profile


# This serializer will be used to display user details in the response.
class UserDisplaySerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'email', 'first_name', 'last_name']


class UserProfileSerializer(serializers.ModelSerializer):
    """
    A serializer for creating and viewing user profiles within a tenant.
    """
    # Use the display serializer for read operations to show user details.
    user = UserDisplaySerializer(read_only=True)

    # These fields are for input only (write-only).
    username = serializers.CharField(write_only=True, required=True)
    email = serializers.EmailField(write_only=True, required=True)
    password = serializers.CharField(write_only=True, required=True)
    group_id = serializers.IntegerField(write_only=True, required=True,
                                        help_text="The integer ID of the group to assign the user to.")
    first_name = serializers.CharField(write_only=True, required=True)
    last_name = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = Profile
        # List all Profile fields for read operations, plus the nested user.
        fields = [
            'id', 'user', 'identifier', 'phone_number', 'date_of_birth', 'joining_date',
            # Include the write-only fields so they are accepted as input.
            'username', 'email', 'password', 'group_id', 'first_name', 'last_name'
        ]
        read_only_fields = ['id', 'user']

    def validate_group_id(self, value):
        """
        Check that the group exists in the current tenant.
        """
        if not Group.objects.filter(id=value).exists():
            raise serializers.ValidationError("A group with this ID does not exist in this school.")
        return value

    def validate_username(self, value):
        """
        Check that the username is unique in the public schema.
        """
        if CustomUser.objects.filter(username=value).exists():
            raise serializers.ValidationError("A user with this username already exists.")
        return value

    @transaction.atomic
    def create(self, validated_data):
        # Pop the write-only fields that don't belong to the Profile model
        username = validated_data.pop('username')
        email = validated_data.pop('email')
        password = validated_data.pop('password')
        group_id = validated_data.pop('group_id')
        first_name = validated_data.pop('first_name')
        last_name = validated_data.pop('last_name')

        # Create the user in the public schema
        user, created = CustomUser.objects.get_or_create(
            email=email,
            defaults={
                'username': username,
                'first_name': first_name,
                'last_name': last_name
            }
        )
        if created:
            user.set_password(password)
            user.save()

        # Add the user to the current tenant
        current_tenant = self.context['request'].tenant
        user.tenants.add(current_tenant)

        # Create the profile in the tenant schema
        profile = Profile.objects.create(user=user, **validated_data)
        prefetch_related_objects([user], 'usertenantmembership_set')

        # Get the group from the current tenant's schema
        group = Group.objects.get(id=group_id)

        # Create the tenant-specific membership link
        UserTenantMembership.objects.create(user=user, group=group)

        return profile
