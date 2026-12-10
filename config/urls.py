from django.contrib import admin
from django.urls import include, path

from core.views import (
    brand_form_view,
    brand_list_view,
    calendar_events_view,
    calendar_move_view,
    calendar_view,
    campaign_create_view,
    campaign_detail_view,
    campaign_list_view,
    generate_view,
    signup_view,
    task_add_view,
    task_delete_view,
    task_list_view,
    task_toggle_view,
)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/signup/", signup_view, name="signup"),
    path("accounts/", include("django.contrib.auth.urls")),
    path("brands/", brand_list_view, name="brand_list"),
    path("brands/new/", brand_form_view, name="brand_create"),
    path("brands/<int:pk>/edit/", brand_form_view, name="brand_edit"),
    path("campaigns/", campaign_list_view, name="campaign_list"),
    path("campaigns/new/", campaign_create_view, name="campaign_create"),
    path("campaigns/<int:pk>/", campaign_detail_view, name="campaign_detail"),
    path("calendar/", calendar_view, name="calendar"),
    path("calendar/events/", calendar_events_view, name="calendar_events"),
    path("calendar/move/<int:pk>/", calendar_move_view, name="calendar_move"),
    path("tasks/", task_list_view, name="task_list"),
    path("tasks/add/", task_add_view, name="task_add"),
    path("tasks/<int:pk>/toggle/", task_toggle_view, name="task_toggle"),
    path("tasks/<int:pk>/delete/", task_delete_view, name="task_delete"),
    path("", generate_view, name="generate"),
]