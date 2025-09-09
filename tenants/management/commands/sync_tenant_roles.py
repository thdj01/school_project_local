from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand
from django_tenants.utils import tenant_context

from permissions.models import GroupRole
from roles.models import Role
from tenants.models import School


class Command(BaseCommand):
    help = 'Syncs system roles to all tenants, creating default groups where they do not exist.'

    def handle(self, *args, **options):
        # Exclude the public tenant from the sync
        all_tenants = School.objects.exclude(schema_name='public')
        all_roles = Role.objects.all()

        for tenant in all_tenants:
            with tenant_context(tenant):
                self.stdout.write(self.style.SUCCESS(f'--- Syncing roles for tenant: {tenant.name} ---'))
                for role in all_roles:
                    group_name = role.get_name_display().replace(" Role", "s")
                    # Check if a group with this role already exists
                    if not GroupRole.objects.filter(role=role).exists():
                        group, created = Group.objects.get_or_create(name=group_name)
                        GroupRole.objects.create(group=group, role=role)
                        self.stdout.write(
                            f'Created and linked group "{group.name}" for role "{role.get_name_display()}"')
                    else:
                        self.stdout.write(f'Group for role "{role.get_name_display()}" already exists.')
