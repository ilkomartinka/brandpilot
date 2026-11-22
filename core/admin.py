from django.contrib import admin

from .models import BrandProfile, Campaign, Post, Task


@admin.register(BrandProfile)
class BrandProfileAdmin(admin.ModelAdmin):
    list_display = ("name", "business_type", "owner", "created_at")
    list_filter = ("business_type",)
    search_fields = ("name",)


admin.site.register(Post)
admin.site.register(Task)
admin.site.register(Campaign)