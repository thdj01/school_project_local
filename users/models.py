from django.contrib.auth.models import AbstractUser
from django.db import models

from school_project.utils import PrefixedUUIDField


class CustomUser(AbstractUser):
    # Add any additional fields here
    id = PrefixedUUIDField(prefix='usr', primary_key=True)
    tenants = models.ManyToManyField(
        'tenants.School',
        blank=True,
        related_name='users'
    )

    class Meta:
        db_table = 'auth_user'
        verbose_name = 'auth_user'
        verbose_name_plural = 'auth_users'
