# In permissions/models.py

from django.contrib.auth.models import Group
from django.db import models

from school_project.utils import PrefixedUUIDField


class GroupRole(models.Model):
    """
    Links a tenant-specific Group to a shared, system-level Role.
    For example, a tenant's "Learners" group can be linked to the "STUDENT" role.
    Table Name: group_role (in tenant schemas)
    """
    id = PrefixedUUIDField(prefix='grp-role', primary_key=True)
    group = models.OneToOneField(Group, on_delete=models.CASCADE)
    role = models.ForeignKey('roles.Role', on_delete=models.CASCADE)

    def __str__(self):
        return f'"{self.group.name}" group has role "{self.role}"'

    class Meta:
        db_table = 'group_role'
        verbose_name = 'Group Role'
        verbose_name_plural = 'Group Roles'

class UserTenantMembership(models.Model):
    """
    This tenant-specific model links a user from the public schema
    to a group within this tenant's schema.
    Table Name: user_tenant_membership (in tenant schemas)
    """
    id = PrefixedUUIDField(prefix='user-tnt-membership', primary_key=True)
    user = models.ForeignKey("users.CustomUser", on_delete=models.CASCADE)
    group = models.ForeignKey("auth.Group", on_delete=models.CASCADE)

    def __str__(self):
        return f'{self.user} is in group "{self.group}"'

    class Meta:
        db_table = 'user_tenant_membership'
        unique_together = ('user', 'group')
        verbose_name = 'User Tenant Membership'
        verbose_name_plural = 'User Tenant Memberships'
