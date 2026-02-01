from django.contrib import admin
from .models import GunUpload


@admin.register(GunUpload)
class GunUploadAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "file", "uploaded_at")
    search_fields = ("name",)
    ordering = ("-uploaded_at",)
