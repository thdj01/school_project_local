import re

from django import forms
from django.conf import settings
from django.contrib import admin
from django.contrib.auth.models import Group
from django_tenants.utils import tenant_context

from permissions.models import GroupRole
from roles.models import Role
from users.models import CustomUser
from .models import School, Domain


# Create a custom form to add fields for the tenant admin
class SchoolForm(forms.ModelForm):
    admin_username = forms.CharField(label="Admin Username", required=True)
    admin_email = forms.EmailField(label="Admin Email", required=True)
    admin_password = forms.CharField(widget=forms.PasswordInput, label="Admin Password", required=True)

    class Meta:
        model = School
        fields = ('name',)


@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    form = SchoolForm
    list_display = ('name', 'schema_name')

    def save_model(self, request, obj, form, change):
        # This logic only runs when creating a new school
        if not change:
            # Get admin details from the form
            admin_username = form.cleaned_data["admin_username"]
            admin_email = form.cleaned_data["admin_email"]
            admin_password = form.cleaned_data["admin_password"]

            # Autopopulate schema_name from the school name
            schema = re.sub(r'[^a-zA-Z0-9]', '', obj.name).lower()
            obj.schema_name = schema

            # Save the school object to create the schema
            super().save_model(request, obj, form, change)

            # Create the domain for the new school
            domain = Domain()
            domain.domain = f'{schema}.{settings.TENANT_DOMAIN_SUFFIX}'
            domain.tenant = obj
            domain.is_primary = True
            domain.save()

            # Create a superuser for the new tenant using the provided details
            with tenant_context(obj):
                tenant_admin = CustomUser.objects.create_superuser(
                    username=admin_username,
                    email=admin_email,
                    password=admin_password
                )
                # Add the new admin to the tenant's user list in the public schema
                tenant_admin.tenants.add(obj)

                # Create default groups and link them to system roles
                all_roles = Role.objects.all()
                for role in all_roles:
                    # Create a group with a descriptive name, e.g., "Students", "Teachers"
                    group, created = Group.objects.get_or_create(name=role.get_name_display().replace(" Role", "s"))
                    # Link this new group to the system role
                    GroupRole.objects.create(group=group, role=role)
        else:
            # If editing an existing school, just save the changes
            super().save_model(request, obj, form, change)


@admin.register(Domain)
class DomainAdmin(admin.ModelAdmin):
    list_display = ('domain', 'tenant', 'is_primary')
