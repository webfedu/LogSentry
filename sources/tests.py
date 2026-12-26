from django.test import TestCase

from .models import (
    DataSourceType,
    DataSource,
    DataStreamType,
    DataFormat,
    DataStream,
    Priority,
)


class DataStreamPriorityTests(TestCase):
    def setUp(self):
        # Create the reusable source and stream metadata for priority tests.
        source_type = DataSourceType.objects.create(
            name="Linux",
            code="linux",
        )

        self.source = DataSource.objects.create(
            name="Linux Server",
            source_type=source_type,
            priority=Priority.CRITICAL,
        )

        # A stream without an override should inherit this source priority.
        stream_type = DataStreamType.objects.create(
            name="Authentication",
            code="auth",
        )

        data_format = DataFormat.objects.create(
            name="Text",
            code="text",
        )

        self.stream = DataStream.objects.create(
            source=self.source,
            name="Auth Log",
            stream_type=stream_type,
            data_format=data_format,
        )

    def test_inherits_source_priority(self):
        # The effective priority must come from the parent source by default.
        self.assertEqual(
            self.stream.effective_priority,
            Priority.CRITICAL,
        )

    def test_uses_own_priority_when_set(self):
        # An explicit stream value must take precedence over inheritance.
        self.stream.priority = Priority.NORMAL

        self.assertEqual(
            self.stream.effective_priority,
            Priority.NORMAL,
        )
    
    def test_stream_priority_is_saved(self):
        # Verify that an explicit priority persists after a database refresh.
        self.stream.priority = Priority.NORMAL
        self.stream.save()

        self.stream.refresh_from_db()

        self.assertEqual(
            self.stream.priority,
            Priority.NORMAL,
        )
        
    def test_stream_priority_reset_to_none(self):
        # Clearing an override restores inheritance from the parent source.
        self.stream.priority = Priority.NORMAL
        self.stream.save()

        self.stream.priority = None
        self.stream.save()
        self.stream.refresh_from_db()

        self.assertIsNone(self.stream.priority)
        self.assertEqual(self.stream.effective_priority, Priority.CRITICAL)