"""
Email notification helpers.
Called from views.py after status changes.
Falls back silently if email is not configured.
"""
import logging
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.translation import gettext as _

logger = logging.getLogger(__name__)


def notify_complaint_submitted(complaint):
    """Send confirmation email to citizen after submission."""
    _send(
        to      = complaint.citizen.email,
        subject = _('Complaint #%(id)s Received — Grievance Portal') % {'id': complaint.id},
        template= 'grievances/email/submitted.html',
        context = {'complaint': complaint},
    )


def notify_status_changed(complaint):
    """Notify citizen when an official updates the status."""
    subject_map = {
        'IN_PROGRESS': _('✅ Your Complaint #%(id)s is Now In Progress'),
        'RESOLVED':    _('🎉 Your Complaint #%(id)s Has Been Resolved'),
        'REJECTED':    _('❌ Update on Your Complaint #%(id)s'),
    }
    subject = subject_map.get(
        complaint.status,
        _('Update on Your Complaint #%(id)s')
    ) % {'id': complaint.id}

    _send(
        to      = complaint.citizen.email,
        subject = subject,
        template= 'grievances/email/status_changed.html',
        context = {'complaint': complaint},
    )


def _send(to, subject, template, context):
    """Internal helper — sends HTML email, falls back silently."""
    if not to:
        return
    try:
        html_body  = render_to_string(template, context)
        # Plain-text fallback: strip tags roughly
        plain_body = html_body.replace('<br>', '\n').replace('</p>', '\n')
        import re
        plain_body = re.sub(r'<[^>]+>', '', plain_body).strip()

        send_mail(
            subject         = subject,
            message         = plain_body,
            html_message    = html_body,
            from_email      = getattr(settings, 'DEFAULT_FROM_EMAIL',
                                      'Grievance Portal <noreply@grievance.gov.in>'),
            recipient_list  = [to],
            fail_silently   = True,
        )
        logger.info(f"Email sent to {to}: {subject}")
    except Exception as e:
        logger.warning(f"Email failed to {to}: {e}")
