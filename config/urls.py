from django.contrib import admin
from django.urls import include, path

from core.views import (
    brand_form_view,
    brand_list_view,
    calendar_events_view,
    calendar_view,
    campaign_create_view,
    campaign_detail_view,
    campaign_list_view,
    generate_view,
    signup_view,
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
    path("", generate_view, name="generate"),
]