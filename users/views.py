from django.contrib import messages
from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    PermissionRequiredMixin,
)
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.views import View
from django.views.generic import CreateView, ListView, TemplateView

from users.forms import UserRegisterForm
from users.models import User


class UserRegisterView(CreateView):
    """Регистрирует неактивного пользователя и отправляет подтверждение."""

    model = User
    form_class = UserRegisterForm
    template_name = "users/register.html"

    def form_valid(self, form):
        """Сохраняет пользователя и отправляет ссылку подтверждения."""
        user = form.save(commit=False)
        user.is_active = False
        user.save()

        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        activation_url = self.request.build_absolute_uri(
            reverse(
                "users:activate",
                kwargs={"uidb64": uid, "token": token},
            )
        )

        send_mail(
            subject="Подтверждение регистрации",
            message=(
                "Для подтверждения регистрации перейдите по ссылке:\n"
                f"{activation_url}"
            ),
            from_email=None,
            recipient_list=[user.email],
        )
        return redirect("users:activation-sent")


class ActivationSentView(TemplateView):
    """Показывает сообщение об отправленной ссылке."""

    template_name = "users/activation_sent.html"


class UserActivateView(View):
    """Активирует пользователя по одноразовому токену."""

    def get(self, request, uidb64, token):
        """Проверяет токен и активирует учетную запись."""
        try:
            user_id = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=user_id)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            user = None

        if user and default_token_generator.check_token(user, token):
            user.is_active = True
            user.is_email_verified = True
            user.save(update_fields=["is_active", "is_email_verified"])
            messages.success(request, "Email подтвержден. Теперь можно войти.")
            return redirect("users:login")

        messages.error(request, "Ссылка подтверждения недействительна.")
        return redirect("users:register")


class UserListView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    ListView,
):
    """Показывает менеджеру список пользователей."""

    model = User
    template_name = "users/user_list.html"
    context_object_name = "users"
    permission_required = "users.view_user"
    raise_exception = True


class UserBlockView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    View,
):
    """Позволяет менеджеру заблокировать пользователя."""

    permission_required = "users.block_user"
    raise_exception = True

    def post(self, request, pk):
        """Устанавливает пользователю признак is_active=False."""
        user = get_object_or_404(User, pk=pk)
        if user == request.user:
            messages.error(request, "Нельзя заблокировать самого себя.")
        else:
            user.is_active = False
            user.save(update_fields=["is_active"])
            messages.success(request, "Пользователь заблокирован.")
        return redirect(reverse_lazy("users:user-list"))
