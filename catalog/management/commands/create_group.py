from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission

class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        group, _ = Group.objects.get_or_create(name="moderator_test")
        group.permissions.add(
            Permission.objects.get(codename="can_unpublish_product"),
            Permission.objects.get(codename="delete_product")
        )