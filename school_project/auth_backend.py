# In your TenantPermissionsBackend
import threading


class TenantPermissionsBackend:
    def has_perm(self, user_obj, perm, obj=None):
        if not user_obj.is_active:
            return False

        # Superusers have all permissions.
        if user_obj.is_superuser:
            return True

        return perm in self.get_all_permissions(user_obj, obj)

    def get_all_permissions(self, user_obj, obj=None):
        # Get request from various sources
        request = None

        # Try to get from user object first
        if hasattr(user_obj, '_current_request'):
            request = user_obj._current_request

        # Try thread-local as fallback
        if request is None:
            current_thread = threading.current_thread()
            request = getattr(current_thread, 'request', None)

        # If we still don't have request, we can't determine tenant context
        if request is None or not hasattr(request, 'tenant'):
            return set()  # Return empty permissions if no tenant context

        # Your existing logic to get permissions for the tenant
        # Replace this with your actual permission fetching logic
        tenant = request.tenant

        # Example: Get all permissions for user in this tenant
        from permissions.models import UserTenantMembership
        permissions = set()

        memberships = UserTenantMembership.objects.filter(
            user=user_obj,
            tenant=tenant
        ).select_related('group__grouprole__role').prefetch_related('group__grouprole__role__permissions')

        for membership in memberships:
            if hasattr(membership.group, 'grouprole'):
                role = membership.group.grouprole.role
                for permission in role.permissions.all():
                    permissions.add(f"{permission.content_type.app_label}.{permission.codename}")

        return permissions