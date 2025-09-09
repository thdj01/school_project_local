from functools import wraps
from rest_framework import permissions
from rest_framework.permissions import BasePermission
from permissions.models import UserTenantMembership


class IsTenantMember(BasePermission):
    """
    Allows access only to users who are members of the current tenant.
    """
    message = "You do not have permission to access this school."

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.tenants.filter(pk=request.tenant.pk).exists()


def require_permission(module_name, action=None):
    """
    Global function that creates a permission class for a given module and action.

    Args:
        module_name (str): The app/module name (e.g., 'permissions', 'users', 'groups')
        action (str, optional): The action ('view', 'add', 'change', 'delete').
                               If None, will be determined from the view action.

    Usage:
        # Static permission
        permission_classes = [IsTenantMember, require_permission('permissions', 'view')]

        # Dynamic permission (action determined from view)
        permission_classes = [IsTenantMember, require_permission('permissions')]
    """

    class _DynamicPermission(BasePermission):
        def has_permission(self, request, view):
            user = request.user
            if not user or not user.is_authenticated:
                return False

            # Determine the action if not provided
            current_action = action
            if current_action is None:
                # Map DRF actions to Django permission actions
                action_mapping = {
                    'list': 'view',
                    'retrieve': 'view',
                    'create': 'add',
                    'update': 'change',
                    'partial_update': 'change',
                    'destroy': 'delete',
                }
                current_action = action_mapping.get(getattr(view, 'action', 'view'), 'view')

            # Construct permission codename: app.action_model
            # For module 'permissions' and action 'view', this becomes 'permissions.view_group'
            model_name = getattr(view, 'permission_model', None)
            if model_name is None:
                # Try to guess model name from viewset
                if hasattr(view, 'queryset') and view.queryset is not None:
                    model_name = view.queryset.model._meta.model_name
                else:
                    # Fallback: use the module name
                    model_name = module_name.lower()

            perm_codename = f"{module_name}.{current_action}_{model_name}"

            return user.has_perm(perm_codename)

    # Set meaningful name for debugging
    _DynamicPermission.__name__ = f"RequirePermission_{module_name}_{action or 'dynamic'}"
    return _DynamicPermission


def permission_required(module_name, action=None):
    """
    Decorator for ViewSets that automatically sets permission classes.

    Args:
        module_name (str): The app/module name
        action (str, optional): Specific action, or None for dynamic

    Usage:
        @permission_required('permissions')
        class GroupViewSet(viewsets.ModelViewSet):
            # Your viewset code here
            pass

        @permission_required('permissions', 'view')
        class GroupViewSet(viewsets.ModelViewSet):
            # Forces 'view' action for all methods
            pass
    """

    def decorator(viewset_class):
        # Set the permission classes
        base_permissions = [IsTenantMember]

        # Add admin or dynamic permission
        dynamic_perm = require_permission(module_name, action)
        viewset_class.permission_classes = base_permissions + [permissions.IsAdminUser | dynamic_perm]

        return viewset_class

    return decorator


# Shorthand functions for common patterns
def view_permission(module_name):
    """Shorthand for view permission"""
    return require_permission(module_name, 'view')


def add_permission(module_name):
    """Shorthand for add permission"""
    return require_permission(module_name, 'add')


def change_permission(module_name):
    """Shorthand for change permission"""
    return require_permission(module_name, 'change')


def delete_permission(module_name):
    """Shorthand for delete permission"""
    return require_permission(module_name, 'delete')


# Advanced: Method-specific permission decorator
def method_permissions(**kwargs):
    """
    Decorator that allows different permissions for different HTTP methods.

    Usage:
        @method_permissions(
            GET='permissions.view',
            POST='permissions.add',
            PUT='permissions.change',
            DELETE='permissions.delete'
        )
        class GroupViewSet(viewsets.ModelViewSet):
            pass
    """

    def decorator(viewset_class):
        original_get_permissions = getattr(viewset_class, 'get_permissions', None)

        def get_permissions(self):
            method = self.request.method
            if method in kwargs:
                module_action = kwargs[method]
                if '.' in module_action:
                    module, action = module_action.split('.', 1)
                    perm_class = require_permission(module, action)
                else:
                    perm_class = require_permission(module_action)

                return [IsTenantMember(), (permissions.IsAdminUser | perm_class)()]

            # Fallback to original method or default
            if original_get_permissions:
                return original_get_permissions(self)
            return super(viewset_class, self).get_permissions()

        viewset_class.get_permissions = get_permissions
        return viewset_class

    return decorator