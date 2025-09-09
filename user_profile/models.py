# In user_profile/models.py

from django.db import models

from school_project.utils import PrefixedUUIDField
from users.models import CustomUser


class Profile(models.Model):
    """
    A tenant-specific profile to hold all extra information for a user.
    Roles are determined by the user's group membership within the tenant.
    Table Name: profile
    """
    id = PrefixedUUIDField(prefix='prof', primary_key=True)
    user = models.OneToOneField('users.CustomUser', on_delete=models.CASCADE)
    identifier = models.CharField(max_length=50, unique=True, help_text="Enrollment or Employee Number")
    profile_image = models.ImageField(upload_to='profile_images/', null=True, blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    date_of_birth = models.DateField()
    joining_date = models.DateField()

    def __str__(self):
        # Accessing the related user's first_name and last_name
        return f"{self.user.first_name} {self.user.last_name}"

    class Meta:
        db_table = 'profile'
        verbose_name = 'Profile'
        verbose_name_plural = 'Profiles'
