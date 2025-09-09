from django.core.management.base import BaseCommand
from roles.models import Role

class Command(BaseCommand):
    help = 'Seeds the database with initial system roles.'

    def handle(self, *args, **options):
        roles_to_create = [
            {'name': 'STUDENT', 'description': 'A student user.'},
            {'name': 'TEACHER', 'description': 'A teacher user.'},
            {'name': 'STAFF', 'description': 'A staff member.'},
            {'name': 'PARENT', 'description': 'A parent user.'},
        ]

        for role_data in roles_to_create:
            role, created = Role.objects.get_or_create(name=role_data['name'], defaults={'description': role_data['description']})
            if created:
                self.stdout.write(self.style.SUCCESS(f'Successfully created role: {role.get_name_display()}'))
            else:
                self.stdout.write(self.style.WARNING(f'Role already exists: {role.get_name_display()}'))