from django.core.management.base import BaseCommand
from core.models import Restaurant

class Command(BaseCommand):
    help = 'Clears the Great Indian Kitchen dummy data'

    def handle(self, *args, **kwargs):
        deleted_count, _ = Restaurant.objects.filter(name="The Great Indian Kitchen").delete()
        self.stdout.write(self.style.SUCCESS(f'Successfully deleted {deleted_count} dummy restaurant(s) and associated data.'))
