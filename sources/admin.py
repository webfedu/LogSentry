from django.contrib import admin

from .models import (
    DataSourceType,
    DataSource,
    DataStreamType,
    DataFormat,
    DataStream,
)


@admin.register(DataSourceType)
class DataSourceTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "code")
    ordering = ("name",)


@admin.register(DataSource)
class DataSourceAdmin(admin.ModelAdmin):
    list_display = ("name", "source_type", "status", "created_at")
    list_filter = ("status", "source_type")
    search_fields = ("name", "description")
    ordering = ("name",)


@admin.register(DataStreamType)
class DataStreamTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "code")
    ordering = ("name",)


@admin.register(DataFormat)
class DataFormatAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "code")
    ordering = ("name",)


@admin.register(DataStream)
class DataStreamAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "source",
        "stream_type",
        "data_format",
        "status",
        "created_at",
    )
    list_filter = ("status", "stream_type", "data_format")
    search_fields = ("name", "source__name")
    ordering = ("name",)