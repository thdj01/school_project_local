import uuid

from django.db import models


def prefixed_uuid(prefix):
    """
    Generates a prefixed UUID.
    Example: prefixed_uuid('prof') -> 'prof_a8a6e5a8-f2b6-4b8e-8b3a-9e6a0a0b9e8c'
    """
    return f"{prefix}-{uuid.uuid4()}"


class PrefixedUUIDField(models.CharField):
    """
    A custom field to automatically generate prefixed UUIDs.

    This field stores the ID as a CharField and automatically generates a
    new prefixed UUID for each new object.
    """

    def __init__(self, prefix, *args, **kwargs):
        self.prefix = prefix
        # Set the max_length to accommodate the prefix, underscore, and 36-char UUID
        kwargs['max_length'] = len(prefix) + 37
        kwargs.setdefault('unique', True)
        kwargs.setdefault('editable', False)
        # Use a lambda to ensure the function is called each time a new default is needed
        kwargs.setdefault('default', lambda: prefixed_uuid(self.prefix))
        super().__init__(*args, **kwargs)

    def deconstruct(self):
        """
        This method is crucial for Django's migration framework. It tells Django
        how to serialize the field and its custom arguments (like 'prefix')
        so it can be reconstructed in migration files.
        """
        name, path, args, kwargs = super().deconstruct()
        # Add our custom 'prefix' argument to the kwargs
        kwargs['prefix'] = self.prefix
        # The 'default' is not serializable, so we remove it. Django will use
        # the field's default logic when creating the table.
        if 'default' in kwargs:
            del kwargs['default']
        return name, path, args, kwargs
