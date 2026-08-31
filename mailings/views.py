from django.contrib import messages
from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    PermissionRequiredMixin,
)
from django.core.cache import cache
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.cache import cache_control, cache_page
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    TemplateView,
    UpdateView,
)

from mailings.forms import MailingForm, MessageForm, RecipientForm
from mailings.models import Attempt, Mailing, Message, Recipient
from mailings.services import send_mailing


class CacheClearMixin:
    """Очищает кеш после изменения данных."""

    def form_valid(self, form):
        """Сохраняет форму и очищает кеш статистики."""
        response = super().form_valid(form)
        cache.clear()
        return response


class OwnerCreateMixin:
    """Записывает текущего пользователя владельцем нового объекта."""

    def form_valid(self, form):
        """Добавляет владельца перед сохранением."""
        form.instance.owner = self.request.user
        return super().form_valid(form)


class OwnerOrManagerQuerysetMixin:
    """Показывает владельцу свои данные, а менеджеру — все."""

    manager_permission = ""

    def get_queryset(self):
        """Ограничивает QuerySet согласно роли пользователя."""
        queryset = super().get_queryset()
        if self.request.user.has_perm(self.manager_permission):
            return queryset
        return queryset.filter(owner=self.request.user)


class OwnerOnlyQuerysetMixin:
    """Разрешает изменение и удаление только владельцу."""

    def get_queryset(self):
        """Возвращает только объекты текущего пользователя."""
        return super().get_queryset().filter(owner=self.request.user)


@method_decorator(cache_page(300), name="dispatch")
@method_decorator(cache_control(public=True, max_age=300), name="dispatch")
class HomeView(TemplateView):
    """Показывает общую статистику с серверным и клиентским кешем."""

    template_name = "mailings/home.html"

    def get_context_data(self, **kwargs):
        """Собирает показатели для главной страницы."""
        context = super().get_context_data(**kwargs)
        current_time = timezone.now()

        for mailing in Mailing.objects.all():
            mailing.update_status()

        context["mailings_count"] = Mailing.objects.count()
        context["active_mailings_count"] = Mailing.objects.filter(
            start_time__lte=current_time,
            end_time__gte=current_time,
            status=Mailing.STATUS_STARTED,
            is_enabled=True,
        ).count()
        context["recipients_count"] = Recipient.objects.count()
        return context


class RecipientListView(
    LoginRequiredMixin,
    OwnerOrManagerQuerysetMixin,
    ListView,
):
    """Показывает получателей пользователя или всех для менеджера."""

    model = Recipient
    template_name = "mailings/recipient_list.html"
    context_object_name = "recipients"
    manager_permission = "mailings.view_recipient"


class RecipientDetailView(
    LoginRequiredMixin,
    OwnerOrManagerQuerysetMixin,
    DetailView,
):
    """Показывает одного получателя."""

    model = Recipient
    template_name = "mailings/recipient_detail.html"
    manager_permission = "mailings.view_recipient"


class RecipientCreateView(
    LoginRequiredMixin,
    OwnerCreateMixin,
    CacheClearMixin,
    CreateView,
):
    """Создает получателя текущего пользователя."""

    model = Recipient
    form_class = RecipientForm
    template_name = "mailings/form.html"
    success_url = reverse_lazy("mailings:recipient-list")


class RecipientUpdateView(
    LoginRequiredMixin,
    OwnerOnlyQuerysetMixin,
    CacheClearMixin,
    UpdateView,
):
    """Изменяет получателя текущего пользователя."""

    model = Recipient
    form_class = RecipientForm
    template_name = "mailings/form.html"
    success_url = reverse_lazy("mailings:recipient-list")


class RecipientDeleteView(
    LoginRequiredMixin,
    OwnerOnlyQuerysetMixin,
    CacheClearMixin,
    DeleteView,
):
    """Удаляет получателя текущего пользователя."""

    model = Recipient
    template_name = "mailings/confirm_delete.html"
    success_url = reverse_lazy("mailings:recipient-list")


class MessageListView(LoginRequiredMixin, OwnerOnlyQuerysetMixin, ListView):
    """Показывает сообщения текущего пользователя."""

    model = Message
    template_name = "mailings/message_list.html"
    context_object_name = "mailing_messages"


class MessageDetailView(
    LoginRequiredMixin,
    OwnerOnlyQuerysetMixin,
    DetailView,
):
    """Показывает одно сообщение текущего пользователя."""

    model = Message
    template_name = "mailings/message_detail.html"


class MessageCreateView(LoginRequiredMixin, OwnerCreateMixin, CreateView):
    """Создает сообщение текущего пользователя."""

    model = Message
    form_class = MessageForm
    template_name = "mailings/form.html"
    success_url = reverse_lazy("mailings:message-list")


class MessageUpdateView(
    LoginRequiredMixin,
    OwnerOnlyQuerysetMixin,
    UpdateView,
):
    """Изменяет сообщение текущего пользователя."""

    model = Message
    form_class = MessageForm
    template_name = "mailings/form.html"
    success_url = reverse_lazy("mailings:message-list")


class MessageDeleteView(
    LoginRequiredMixin,
    OwnerOnlyQuerysetMixin,
    DeleteView,
):
    """Удаляет сообщение текущего пользователя."""

    model = Message
    template_name = "mailings/confirm_delete.html"
    success_url = reverse_lazy("mailings:message-list")


class MailingListView(
    LoginRequiredMixin,
    OwnerOrManagerQuerysetMixin,
    ListView,
):
    """Показывает рассылки пользователя или все для менеджера."""

    model = Mailing
    template_name = "mailings/mailing_list.html"
    context_object_name = "mailings"
    manager_permission = "mailings.view_mailing"

    def get_queryset(self):
        """Обновляет статусы доступных пользователю рассылок."""
        queryset = super().get_queryset()
        for mailing in queryset:
            mailing.update_status()
        return queryset


class MailingDetailView(
    LoginRequiredMixin,
    OwnerOrManagerQuerysetMixin,
    DetailView,
):
    """Показывает рассылку и обновляет ее динамический статус."""

    model = Mailing
    template_name = "mailings/mailing_detail.html"
    manager_permission = "mailings.view_mailing"

    def get_object(self, queryset=None):
        """Получает рассылку и пересчитывает статус."""
        mailing = super().get_object(queryset)
        mailing.update_status()
        return mailing


class MailingCreateView(
    LoginRequiredMixin,
    OwnerCreateMixin,
    CacheClearMixin,
    CreateView,
):
    """Создает рассылку текущего пользователя."""

    model = Mailing
    form_class = MailingForm
    template_name = "mailings/form.html"
    success_url = reverse_lazy("mailings:mailing-list")

    def get_form_kwargs(self):
        """Передает пользователя форме для фильтрации полей."""
        kwargs = super().get_form_kwargs()
        kwargs["owner"] = self.request.user
        return kwargs


class MailingUpdateView(
    LoginRequiredMixin,
    OwnerOnlyQuerysetMixin,
    CacheClearMixin,
    UpdateView,
):
    """Изменяет рассылку текущего пользователя."""

    model = Mailing
    form_class = MailingForm
    template_name = "mailings/form.html"
    success_url = reverse_lazy("mailings:mailing-list")

    def get_form_kwargs(self):
        """Передает пользователя форме для фильтрации полей."""
        kwargs = super().get_form_kwargs()
        kwargs["owner"] = self.request.user
        return kwargs


class MailingDeleteView(
    LoginRequiredMixin,
    OwnerOnlyQuerysetMixin,
    CacheClearMixin,
    DeleteView,
):
    """Удаляет рассылку текущего пользователя."""

    model = Mailing
    template_name = "mailings/confirm_delete.html"
    success_url = reverse_lazy("mailings:mailing-list")


class MailingSendView(LoginRequiredMixin, View):
    """Запускает выбранную рассылку по требованию пользователя."""

    def post(self, request, pk):
        """Отправляет письма и выводит результат пользователю."""
        mailing = get_object_or_404(Mailing, pk=pk, owner=request.user)

        try:
            attempts = send_mailing(mailing)
        except ValueError as error:
            messages.error(request, str(error))
        else:
            successful_count = sum(
                attempt.status == Attempt.STATUS_SUCCESS
                for attempt in attempts
            )
            messages.success(
                request,
                (
                    f"Рассылка завершена. Успешно отправлено: "
                    f"{successful_count} из {len(attempts)}."
                ),
            )

        return redirect(reverse("mailings:mailing-detail", kwargs={"pk": pk}))


class MailingDisableView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    View,
):
    """Позволяет менеджеру отключить рассылку."""

    permission_required = "mailings.disable_mailing"
    raise_exception = True

    def post(self, request, pk):
        """Устанавливает рассылке is_enabled=False."""
        mailing = get_object_or_404(Mailing, pk=pk)
        mailing.is_enabled = False
        mailing.save(update_fields=["is_enabled"])
        cache.clear()
        messages.success(request, "Рассылка отключена.")
        return redirect("mailings:mailing-detail", pk=pk)


class StatisticsView(LoginRequiredMixin, TemplateView):
    """Показывает статистику рассылок текущего пользователя."""

    template_name = "mailings/statistics.html"

    def get_context_data(self, **kwargs):
        """Считает успешные, неуспешные и все отправленные письма."""
        context = super().get_context_data(**kwargs)
        attempts = Attempt.objects.filter(
            mailing__owner=self.request.user
        )
        context["total"] = attempts.count()
        context["successful"] = attempts.filter(
            status=Attempt.STATUS_SUCCESS
        ).count()
        context["failed"] = attempts.filter(
            status=Attempt.STATUS_FAILED
        ).count()
        return context
