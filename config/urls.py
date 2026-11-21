from django.contrib import admin
from django.urls import path

from core.views import generate_view

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", generate_view, name="generate"),
]