from django.db import models


# Reusable classification for configured data sources.
class DataSourceType(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


# A configured source can provide multiple data streams.
class DataSource(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        DISABLED = "disabled", "Disabled"
        ARCHIVED = "archived", "Archived"

    name = models.CharField(max_length=150)
    source_type = models.ForeignKey(
        DataSourceType,
        on_delete=models.PROTECT,
        related_name="sources",
    )
    description = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


# Reusable classification for the purpose of a data stream.
class DataStreamType(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


# Reusable description of an incoming data representation.
class DataFormat(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


# A configured stream belongs to one source and uses one type and format.
class DataStream(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        DISABLED = "disabled", "Disabled"
        ARCHIVED = "archived", "Archived"

    source = models.ForeignKey(
        DataSource,
        on_delete=models.PROTECT,
        related_name="streams",
    )
    name = models.CharField(max_length=150)
    stream_type = models.ForeignKey(
        DataStreamType,
        on_delete=models.PROTECT,
        related_name="streams",
    )
    data_format = models.ForeignKey(
        DataFormat,
        on_delete=models.PROTECT,
        related_name="streams",
    )
    description = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.source.name} — {self.name}"
