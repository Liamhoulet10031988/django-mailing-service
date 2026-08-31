from django.urls import path

from mailings.apps import MailingsConfig
from mailings.views import (
    HomeView,
    MailingCreateView,
    MailingDeleteView,
    MailingDetailView,
    MailingDisableView,
    MailingListView,
    MailingSendView,
    MailingUpdateView,
    MessageCreateView,
    MessageDeleteView,
    MessageDetailView,
    MessageListView,
    MessageUpdateView,
    RecipientCreateView,
    RecipientDeleteView,
    RecipientDetailView,
    RecipientListView,
    RecipientUpdateView,
    StatisticsView,
)

app_name = MailingsConfig.name

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("recipients/", RecipientListView.as_view(), name="recipient-list"),
    path(
        "recipients/create/",
        RecipientCreateView.as_view(),
        name="recipient-create",
    ),
    path(
        "recipients/<int:pk>/",
        RecipientDetailView.as_view(),
        name="recipient-detail",
    ),
    path(
        "recipients/<int:pk>/update/",
        RecipientUpdateView.as_view(),
        name="recipient-update",
    ),
    path(
        "recipients/<int:pk>/delete/",
        RecipientDeleteView.as_view(),
        name="recipient-delete",
    ),
    path("messages/", MessageListView.as_view(), name="message-list"),
    path(
        "messages/create/",
        MessageCreateView.as_view(),
        name="message-create",
    ),
    path(
        "messages/<int:pk>/",
        MessageDetailView.as_view(),
        name="message-detail",
    ),
    path(
        "messages/<int:pk>/update/",
        MessageUpdateView.as_view(),
        name="message-update",
    ),
    path(
        "messages/<int:pk>/delete/",
        MessageDeleteView.as_view(),
        name="message-delete",
    ),
    path("mailings/", MailingListView.as_view(), name="mailing-list"),
    path(
        "mailings/create/",
        MailingCreateView.as_view(),
        name="mailing-create",
    ),
    path(
        "mailings/<int:pk>/",
        MailingDetailView.as_view(),
        name="mailing-detail",
    ),
    path(
        "mailings/<int:pk>/update/",
        MailingUpdateView.as_view(),
        name="mailing-update",
    ),
    path(
        "mailings/<int:pk>/delete/",
        MailingDeleteView.as_view(),
        name="mailing-delete",
    ),
    path(
        "mailings/<int:pk>/send/",
        MailingSendView.as_view(),
        name="mailing-send",
    ),
    path(
        "mailings/<int:pk>/disable/",
        MailingDisableView.as_view(),
        name="mailing-disable",
    ),
    path("statistics/", StatisticsView.as_view(), name="statistics"),
]
