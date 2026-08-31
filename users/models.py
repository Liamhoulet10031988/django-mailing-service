from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Пользователь сервиса с авторизацией по email."""

    email = models.EmailField(
        unique=True,
        verbose_name="Электронная почта",
    )
    is_email_verified = models.BooleanField(
        default=False,
        verbose_name="Email подтвержден",
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
        permissions = [
            ("block_user", "Может блокировать пользователей"),
        ]

    def __str__(self):
        """Возвращает email пользователя."""
        return self.email
