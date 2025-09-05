from django.core.management import BaseCommand
from users.models import User


class Command(BaseCommand):
    def handle(self, *args, **options):
        user = User.objects.create(email='alexeykrotov7@mail.com')
        user.set_password('Krotecki7')
        user.is_active = True
        user.is_staff = True
        user.is_superuser = True
        user.save()
