from django.core.management.base import BaseCommand
from apps.accounts.models import CustomUser
from faker import Faker

class Command(BaseCommand):
    #help = "Seed database with fake data"

    def handle(self, *args, **kwargs):
        fake = Faker()
        
        # Generate and add 50 fake records
        for _ in range(50):
            CustomUser.objects.create(
                username=fake.user_name(),
                email=fake.email(),
                first_name=fake.first_name(),
                last_name=fake.last_name(),
                date_joined=fake.date_time_this_year(),
            )
        self.stdout.write(self.style.SUCCESS('Successfully seeded data!'))