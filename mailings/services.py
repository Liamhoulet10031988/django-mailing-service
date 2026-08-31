from django.core.cache import cache
from django.core.mail import send_mail
from django.utils import timezone

from mailings.models import Attempt


def send_mailing(mailing):
    """Отправляет письма и пакетно сохраняет все попытки."""
    current_time = timezone.now()
    mailing.update_status()

    if not mailing.is_enabled:
        raise ValueError("Рассылка отключена менеджером.")

    if not mailing.start_time <= current_time <= mailing.end_time:
        raise ValueError("Сейчас отправка этой рассылки запрещена.")

    attempts = []

    for recipient in mailing.recipients.all():
        try:
            sent_count = send_mail(
                subject=mailing.message.subject,
                message=mailing.message.body,
                from_email=None,
                recipient_list=[recipient.email],
            )
            if sent_count:
                status = Attempt.STATUS_SUCCESS
                server_response = "Письмо отправлено."
            else:
                status = Attempt.STATUS_FAILED
                server_response = "Почтовый сервер не принял письмо."
        except Exception as error:
            status = Attempt.STATUS_FAILED
            server_response = str(error)

        attempts.append(
            Attempt(
                mailing=mailing,
                status=status,
                server_response=server_response,
            )
        )

    Attempt.objects.bulk_create(attempts)
    cache.clear()
    return attempts
