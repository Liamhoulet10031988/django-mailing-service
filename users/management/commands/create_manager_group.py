from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    """Создает группу менеджеров и назначает ей права."""

    help = "Создает или обновляет группу Менеджеры"

    def handle(self, *args, **options):
        """Назначает группе разрешенные заданием права."""
        group, _ = Group.objects.get_or_create(name="Менеджеры")
        permissions = Permission.objects.filter(
            codename__in=(
                "view_user",
                "block_user",
                "view_recipient",
                "view_mailing",
                "disable_mailing",
            )
        )
        group.permissions.set(permissions)
        self.stdout.write(
            self.style.SUCCESS("Группа Менеджеры создана или обновлена")
        )
