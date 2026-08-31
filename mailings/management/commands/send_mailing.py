from django.core.management.base import BaseCommand, CommandError

from mailings.models import Mailing
from mailings.services import send_mailing


class Command(BaseCommand):
    """Запускает рассылку по ее идентификатору."""

    help = "Отправляет выбранную рассылку"

    def add_arguments(self, parser):
        """Добавляет обязательный аргумент mailing_id."""
        parser.add_argument("mailing_id", type=int)

    def handle(self, *args, **options):
        """Находит и запускает рассылку."""
        mailing_id = options["mailing_id"]

        try:
            mailing = Mailing.objects.get(pk=mailing_id)
            attempts = send_mailing(mailing)
        except Mailing.DoesNotExist as error:
            raise CommandError("Рассылка не найдена.") from error
        except ValueError as error:
            raise CommandError(str(error)) from error

        successful_count = sum(
            attempt.status == attempt.STATUS_SUCCESS for attempt in attempts
        )
        self.stdout.write(
            self.style.SUCCESS(
                (
                    f"Создано попыток: {len(attempts)}. "
                    f"Успешных: {successful_count}."
                )
            )
        )
