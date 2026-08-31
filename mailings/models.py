from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Recipient(models.Model):
    """Получатель сообщений рассылки."""

    email = models.EmailField(
        unique=True,
        verbose_name="Электронная почта",
    )
    full_name = models.CharField(
        max_length=250,
        verbose_name="Ф. И. О.",
    )
    comment = models.TextField(
        blank=True,
        verbose_name="Комментарий",
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="recipients",
        verbose_name="Владелец",
    )

    class Meta:
        verbose_name = "Получатель"
        verbose_name_plural = "Получатели"

    def __str__(self):
        """Возвращает имя и email получателя."""
        return f"{self.full_name} ({self.email})"


class Message(models.Model):
    """Тема и текст письма для рассылки."""

    subject = models.CharField(
        max_length=250,
        verbose_name="Тема письма",
    )
    body = models.TextField(verbose_name="Тело письма")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="mailing_messages",
        verbose_name="Владелец",
    )

    class Meta:
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"

    def __str__(self):
        """Возвращает тему сообщения."""
        return self.subject


class Mailing(models.Model):
    """Рассылка сообщения выбранным получателям."""

    STATUS_CREATED = "Создана"
    STATUS_STARTED = "Запущена"
    STATUS_FINISHED = "Завершена"

    STATUS_CHOICES = (
        (STATUS_CREATED, "Создана"),
        (STATUS_STARTED, "Запущена"),
        (STATUS_FINISHED, "Завершена"),
    )

    start_time = models.DateTimeField(
        verbose_name="Дата и время начала отправки",
    )
    end_time = models.DateTimeField(
        verbose_name="Дата и время окончания отправки",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_CREATED,
        verbose_name="Статус",
    )
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        related_name="mailings",
        verbose_name="Сообщение",
    )
    recipients = models.ManyToManyField(
        Recipient,
        related_name="mailings",
        verbose_name="Получатели",
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="mailings",
        verbose_name="Владелец",
    )
    is_enabled = models.BooleanField(
        default=True,
        verbose_name="Рассылка включена",
    )

    class Meta:
        verbose_name = "Рассылка"
        verbose_name_plural = "Рассылки"
        permissions = [
            ("disable_mailing", "Может отключать рассылки"),
        ]

    def __str__(self):
        """Возвращает понятное название рассылки."""
        return f"Рассылка №{self.pk}: {self.message.subject}"

    def clean(self):
        """Проверяет даты создания рассылки."""
        super().clean()
        errors = {}

        if self.start_time and self._state.adding:
            if self.start_time < timezone.now():
                errors["start_time"] = (
                    "Дата начала рассылки не может быть в прошлом."
                )

        if self.start_time and self.end_time:
            if self.start_time >= self.end_time:
                errors["end_time"] = (
                    "Дата окончания должна быть позже даты начала."
                )

        if errors:
            raise ValidationError(errors)

    def update_status(self):
        """Вычисляет статус по текущему времени и сохраняет его в базе."""
        current_time = timezone.now()

        if current_time < self.start_time:
            new_status = self.STATUS_CREATED
        elif current_time <= self.end_time:
            new_status = self.STATUS_STARTED
        else:
            new_status = self.STATUS_FINISHED

        if self.status != new_status:
            self.status = new_status
            self.save(update_fields=["status"])

        return self.status


class Attempt(models.Model):
    """Результат одной попытки отправки письма получателю."""

    STATUS_SUCCESS = "Успешно"
    STATUS_FAILED = "Не успешно"

    STATUS_CHOICES = (
        (STATUS_SUCCESS, "Успешно"),
        (STATUS_FAILED, "Не успешно"),
    )

    attempt_time = models.DateTimeField(
        default=timezone.now,
        verbose_name="Дата и время попытки",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        verbose_name="Статус",
    )
    server_response = models.TextField(
        blank=True,
        verbose_name="Ответ почтового сервера",
    )
    mailing = models.ForeignKey(
        Mailing,
        on_delete=models.CASCADE,
        related_name="attempts",
        verbose_name="Рассылка",
    )

    class Meta:
        verbose_name = "Попытка рассылки"
        verbose_name_plural = "Попытки рассылок"

    def __str__(self):
        """Возвращает статус и время попытки."""
        return f"{self.status}: {self.attempt_time:%d.%m.%Y %H:%M}"
