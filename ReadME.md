# Django Multitenant Project

This project is a **multi-tenant Django application** using `django-tenants`.
It supports multiple schools/organizations, each isolated with its own schema, while sharing the same Django project.

## Features

* Multi-tenancy with PostgreSQL schemas.
* Tenant & domain management.
* Role seeding and syncing.
* Easy Docker setup.
* Domain update utility for migrating between environments.

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/neelpanchal03/school_project.git
cd school_project
```

### 2. Build and start Docker

```bash
docker-compose up --build -d
```

### 3. Run migrations

```bash
docker-compose exec web python manage.py migrate_schemas --shared
```

---

## Tenant Setup

### Create the **public tenant**

```bash
docker-compose exec web python manage.py shell
```

Inside the shell:

```python
from tenants.models import School, Domain

# Create the public tenant
tenant = School(schema_name='public', name='Public School')
tenant.save()

# Add a domain for the public tenant
domain = Domain()
domain.domain = 'localhost'   # Or your main domain
domain.tenant = tenant
domain.is_primary = True
domain.save()
```

---

## Management Commands

### 1. Seed roles into the system

```bash
docker-compose exec web python manage.py seed_role
```

### 2. Sync roles across existing tenants

```bash
docker-compose exec web python manage.py sync_tenant_role
```

### 3. Update domains across all tenants

Bulk update tenant domains when moving from one environment to another.

**Command syntax:**

```bash
docker-compose exec web python manage.py update_tenant <old_suffix> <new_suffix>
```

**Example:**

```bash
docker-compose exec web python manage.py update_tenant localhost myplatform.com
```

This will replace:

```
school1.localhost → school1.myplatform.com
school2.localhost → school2.myplatform.com
```

---

## Notes

* Make sure PostgreSQL supports schemas (enabled by default).
* Always create the **public tenant** first.
* Use `sync_tenant_role` whenever new tenants are added to keep roles consistent.
* Use `update_tenant` when migrating between domains (dev → staging → prod).
