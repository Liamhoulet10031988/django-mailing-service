from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from users.models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Настройка пользователя в административной панели."""

    fieldsets = UserAdmin.fieldsets + (
        ("Подтверждение email", {"fields": ("is_email_verified",)}),
    )
