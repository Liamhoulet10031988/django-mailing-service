from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone

from mailings.models import Mailing, Message, Recipient


class FormStyleMixin:
    """Добавляет Bootstrap-классы полям формы."""

    def __init__(self, *args, **kwargs):
        """Стилизует поля в зависимости от типа виджета."""
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                css_class = "form-check-input"
            elif isinstance(field.widget, forms.Select):
                css_class = "form-select"
            else:
                css_class = "form-control"
            field.widget.attrs["class"] = css_class


class RecipientForm(FormStyleMixin, forms.ModelForm):
    """Создает и редактирует получателя."""

    class Meta:
        model = Recipient
        fields = ("email", "full_name", "comment")


class MessageForm(FormStyleMixin, forms.ModelForm):
    """Создает и редактирует сообщение."""

    class Meta:
        model = Message
        fields = ("subject", "body")


class MailingForm(FormStyleMixin, forms.ModelForm):
    """Создает и редактирует рассылку с проверкой дат."""

    class Meta:
        model = Mailing
        fields = (
            "start_time",
            "end_time",
            "message",
            "recipients",
        )
        widgets = {
            "start_time": forms.DateTimeInput(
                attrs={"type": "datetime-local"}
            ),
            "end_time": forms.DateTimeInput(
                attrs={"type": "datetime-local"}
            ),
            "recipients": forms.SelectMultiple(attrs={"size": 8}),
        }

    def __init__(self, *args, owner=None, **kwargs):
        """Оставляет в списках только данные текущего пользователя."""
        super().__init__(*args, **kwargs)
        if owner is not None:
            self.fields["message"].queryset = Message.objects.filter(
                owner=owner
            )
            self.fields["recipients"].queryset = Recipient.objects.filter(
                owner=owner
            )

    def clean_start_time(self):
        """Запрещает новую дату начала в прошлом."""
        start_time = self.cleaned_data["start_time"]
        old_start_time = None

        if self.instance.pk:
            old_mailing = Mailing.objects.get(pk=self.instance.pk)
            old_start_time = old_mailing.start_time

        if start_time < timezone.now() and start_time != old_start_time:
            raise ValidationError(
                "Дата начала рассылки не может быть в прошлом."
            )
        return start_time

    def clean(self):
        """Проверяет, что начало находится раньше окончания."""
        cleaned_data = super().clean()
        start_time = cleaned_data.get("start_time")
        end_time = cleaned_data.get("end_time")

        if start_time and end_time and start_time >= end_time:
            raise ValidationError(
                "Дата окончания должна быть позже даты начала."
            )

        return cleaned_data
