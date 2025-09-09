# In roles/models.py

from django.db import models

from school_project.utils import PrefixedUUIDField


class Role(models.Model):
    """
    A shared, system-level definition of a core role (e.g., STUDENT, TEACHER).
    This allows the application to identify user types without hardcoding group names.
    Table Name: roles (in public schema)
    """
    ROLE_CHOICES = [
        ('STUDENT', 'Student Role'),
        ('TEACHER', 'Teacher Role'),
        ('STAFF', 'Staff Role'),
        ('PARENT', 'Parent Role'),
    ]
    id = PrefixedUUIDField(prefix='role', primary_key=True)
    name = models.CharField(max_length=50, unique=True, choices=ROLE_CHOICES)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.get_name_display()

    class Meta:
        db_table = 'roles'
        verbose_name = 'Role'
        verbose_name_plural = 'Roles'
