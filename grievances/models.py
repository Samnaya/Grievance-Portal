from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class Department(models.Model):
    name = models.CharField(_('Department Name'), max_length=150, unique=True)
    description = models.TextField(_('Description'), blank=True)

    def __str__(self):
        return self.name


class Location(models.Model):
    state    = models.CharField(_('State'),    max_length=100)
    district = models.CharField(_('District'), max_length=100)
    pincode  = models.CharField(_('Pincode'),  max_length=10)

    # GeoJSON centroid for map display (filled by seed or admin)
    latitude  = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    class Meta:
        unique_together = ('state', 'district', 'pincode')
        verbose_name        = _('Location')
        verbose_name_plural = _('Locations')

    def __str__(self):
        return f"{self.district}, {self.state} - {self.pincode}"


class IssueCategory(models.Model):
    name       = models.CharField(_('Issue Category'), max_length=100)
    department = models.ForeignKey(
        Department, on_delete=models.CASCADE, related_name='categories'
    )

    class Meta:
        verbose_name        = _('Issue Category')
        verbose_name_plural = _('Issue Categories')

    def __str__(self):
        return f"{self.name} ({self.department.name})"


class Complaint(models.Model):
    STATUS_CHOICES = [
        ('PENDING',     _('Pending Routing')),
        ('ROUTED',      _('Routed to Department')),
        ('IN_PROGRESS', _('Legit - In Progress')),
        ('REJECTED',    _('Fake/Invalid')),
        ('RESOLVED',    _('Resolved')),
    ]

    AI_VERDICT_CHOICES = [
        ('PENDING',  _('Not Analysed')),
        ('PASS',     _('AI Verified')),
        ('REVIEW',   _('Needs Manual Review')),
        ('FAIL',     _('AI Flagged')),
    ]

    # ── Core fields ──────────────────────────────────────────
    citizen             = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='complaints'
    )
    location            = models.ForeignKey(
        Location, on_delete=models.PROTECT, related_name='complaints'
    )
    category            = models.ForeignKey(
        IssueCategory, on_delete=models.PROTECT, related_name='complaints'
    )
    assigned_department = models.ForeignKey(
        Department, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='assigned_complaints'
    )

    title       = models.CharField(_('Complaint Title'), max_length=200)
    description = models.TextField(_('Description'))

    # ── Evidence ─────────────────────────────────────────────
    evidence = models.ImageField(
        _('Evidence Photo'), upload_to='evidence/', null=True, blank=True
    )

    # ── Voice complaint ───────────────────────────────────────
    voice_recording = models.FileField(
        _('Voice Recording'), upload_to='voice/', null=True, blank=True
    )
    voice_language  = models.CharField(
        _('Voice Language'), max_length=10, blank=True,
        choices=[('en-IN', 'English'), ('hi-IN', 'Hindi'), ('ml-IN', 'Malayalam')]
    )

    # ── GPS location (exact pin from browser) ─────────────────
    gps_latitude  = models.FloatField(_('GPS Latitude'),  null=True, blank=True)
    gps_longitude = models.FloatField(_('GPS Longitude'), null=True, blank=True)
    gps_accuracy  = models.FloatField(_('GPS Accuracy (m)'), null=True, blank=True)

    # ── AI image verification ─────────────────────────────────
    ai_verdict          = models.CharField(
        _('AI Verdict'), max_length=10,
        choices=AI_VERDICT_CHOICES, default='PENDING'
    )
    ai_confidence       = models.FloatField(_('AI Confidence %'), null=True, blank=True)
    ai_reason           = models.TextField(_('AI Reason'), blank=True)
    ai_override_by      = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='ai_overrides'
    )
    ai_override_reason  = models.TextField(_('AI Override Reason'), blank=True)

    # ── Status & remarks ─────────────────────────────────────
    status           = models.CharField(
        _('Status'), max_length=20, choices=STATUS_CHOICES, default='PENDING'
    )
    official_remarks = models.TextField(_('Remarks from Department'), blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering            = ['-created_at']
        verbose_name        = _('Complaint')
        verbose_name_plural = _('Complaints')

    def __str__(self):
        return f"#{self.id} - {self.title} ({self.get_status_display()})"

    @property
    def has_gps(self):
        return self.gps_latitude is not None and self.gps_longitude is not None


class ComplaintStatusLog(models.Model):
    """Immutable audit trail — one row per status change."""
    complaint  = models.ForeignKey(
        Complaint, on_delete=models.CASCADE, related_name='status_logs'
    )
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    old_status = models.CharField(max_length=20)
    new_status = models.CharField(max_length=20)
    remarks    = models.TextField(blank=True)
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['changed_at']

    def __str__(self):
        return f"#{self.complaint_id}: {self.old_status} → {self.new_status}"
