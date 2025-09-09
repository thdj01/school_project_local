from django.db import models
from django_tenants.models import TenantMixin, DomainMixin

from school_project.utils import PrefixedUUIDField


class School(TenantMixin):
    id = PrefixedUUIDField(prefix='school', primary_key=True)
    name = models.CharField(max_length=100)
    created_on = models.DateField(auto_now_add=True)

    # default true, schema will be automatically created and synced when it is saved
    auto_create_schema = True


class Domain(DomainMixin):
    pass
