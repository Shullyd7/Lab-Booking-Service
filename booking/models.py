from django.db import models
from django.contrib.auth.models import User


class TestRequest(models.Model):
    STATUS_REQUESTED = 'requested'
    STATUS_SAMPLE_COLLECTED = 'sample_collected'
    STATUS_PROCESSING = 'processing'
    STATUS_RESULT_READY = 'result_ready'

    STATUS_PIPELINE = [
        STATUS_REQUESTED,
        STATUS_SAMPLE_COLLECTED,
        STATUS_PROCESSING,
        STATUS_RESULT_READY,
    ]

    STATUS_CHOICES = [
        (STATUS_REQUESTED, 'Requested'),
        (STATUS_SAMPLE_COLLECTED, 'Sample Collected'),
        (STATUS_PROCESSING, 'Processing'),
        (STATUS_RESULT_READY, 'Result Ready'),
    ]

    # Bootstrap badge colour per stage
    STATUS_COLOURS = {
        STATUS_REQUESTED: 'secondary',
        STATUS_SAMPLE_COLLECTED: 'info',
        STATUS_PROCESSING: 'warning',
        STATUS_RESULT_READY: 'success',
    }

    patient = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='test_requests'
    )
    test_name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default=STATUS_REQUESTED
    )
    # Populated by lab staff when advancing to result_ready
    result_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"#{self.pk} – {self.test_name} ({self.get_status_display()})"

    @property
    def status_colour(self):
        return self.STATUS_COLOURS.get(self.status, 'dark')

    @property
    def next_status(self):
        try:
            idx = self.STATUS_PIPELINE.index(self.status)
        except ValueError:
            return None
        next_idx = idx + 1
        return self.STATUS_PIPELINE[next_idx] if next_idx < len(self.STATUS_PIPELINE) else None

    @property
    def next_status_display(self):
        ns = self.next_status
        return dict(self.STATUS_CHOICES).get(ns) if ns else None

    def get_timeline(self):
        """Return pipeline steps with completion metadata for template rendering."""
        labels = dict(self.STATUS_CHOICES)
        current_idx = self.STATUS_PIPELINE.index(self.status)
        return [
            {
                'key': key,
                'label': labels[key],
                'done': i <= current_idx,
                'current': i == current_idx,
                'colour': self.STATUS_COLOURS.get(key, 'dark'),
            }
            for i, key in enumerate(self.STATUS_PIPELINE)
        ]

    def advance(self, result_notes=''):
        """Advance to the next pipeline stage. Returns True if advanced."""
        from .notifications import notify_result_ready
        ns = self.next_status
        if ns is None:
            return False
        self.status = ns
        if ns == self.STATUS_RESULT_READY and result_notes:
            self.result_notes = result_notes
        self.save()
        if self.status == self.STATUS_RESULT_READY:
            notify_result_ready(self)
        return True
