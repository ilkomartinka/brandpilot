from django.contrib import admin
from django.urls import include, path

from core.views import generate_view, signup_view

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/signup/", signup_view, name="signup"),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", generate_view, name="generate"),
]