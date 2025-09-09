from django.core.management.base import BaseCommand

from tenants.models import Domain


class Command(BaseCommand):
    help = 'Updates the domain suffix for all tenants.'

    def add_arguments(self, parser):
        parser.add_argument('old_suffix', type=str, help='The old domain suffix (e.g., localhost)')
        parser.add_argument('new_suffix', type=str, help='The new domain suffix (e.g., subplatform.com)')

    def handle(self, *args, **options):
        old_suffix = options['old_suffix']
        new_suffix = options['new_suffix']

        self.stdout.write(f"Looking for domains ending with '.{old_suffix}'...")

        domains_to_update = Domain.objects.filter(domain__endswith=f'.{old_suffix}')

        if not domains_to_update.exists():
            self.stdout.write(self.style.WARNING('No domains found with the old suffix. Nothing to do.'))
            return

        updated_count = 0
        for domain in domains_to_update:
            old_domain_name = domain.domain
            new_domain_name = old_domain_name.replace(f'.{old_suffix}', f'.{new_suffix}')
            domain.domain = new_domain_name
            domain.save()
            updated_count += 1
            self.stdout.write(f'Updated {old_domain_name} -> {new_domain_name}')

        self.stdout.write(self.style.SUCCESS(f'Successfully updated {updated_count} domains.'))
