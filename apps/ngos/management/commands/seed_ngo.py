from django.core.management.base import BaseCommand
from ngos.models import Ngo
from faker import Faker

class Command(BaseCommand):
    #help = "Seed database with fake data"

    def handle(self, *args, **kwargs):
        fake = Faker()
        
        # Generate and add 50 fake records
        for _ in range(50):
            Ngo.objects.create(
                name=fake.name(),
                description=fake.text(max_nb_chars=120),
                address=fake.address(),
                created_at=fake.date_time_this_year(),
            )
        self.stdout.write(self.style.SUCCESS('Successfully seeded data!'))