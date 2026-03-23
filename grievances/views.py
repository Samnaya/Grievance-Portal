import csv
import json
import os

from django.conf import settings
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from .ai_verification import analyse_image
from .decorators import admin_required, citizen_required, official_required
from .forms import ComplaintForm, OfficialComplaintUpdateForm, AIOverrideForm
from .notifications import notify_complaint_submitted, notify_status_changed
from .models import (Complaint, ComplaintStatusLog, Department,
                     IssueCategory, Location)


# ─────────────────────────────────────────────────────────────
# CITIZEN VIEWS
# ─────────────────────────────────────────────────────────────

@citizen_required
def submit_complaint(request):
    if request.method == 'POST':
        form = ComplaintForm(request.POST, request.FILES)
        if form.is_valid():
            complaint = form.save(commit=False)
            complaint.citizen = request.user

            # GPS coords from hidden form fields
            lat = request.POST.get('gps_latitude', '').strip()
            lng = request.POST.get('gps_longitude', '').strip()
            acc = request.POST.get('gps_accuracy', '').strip()
            if lat and lng:
                try:
                    complaint.gps_latitude  = float(lat)
                    complaint.gps_longitude = float(lng)
                    complaint.gps_accuracy  = float(acc) if acc else None
                except ValueError:
                    pass

            # Voice recording
            if 'voice_recording' in request.FILES:
                complaint.voice_recording = request.FILES['voice_recording']
                complaint.voice_language  = request.POST.get('voice_language', 'en-IN')

            complaint.save()  # signals auto-route here

            # ── AI image verification (async-style: run after save) ──
            if complaint.evidence:
                img_path = os.path.join(settings.MEDIA_ROOT, complaint.evidence.name)
                if os.path.exists(img_path):
                    result = analyse_image(img_path)
                    complaint.ai_verdict     = result['verdict']
                    complaint.ai_confidence  = result['confidence']
                    complaint.ai_reason      = result['reason']
                    complaint.save(update_fields=['ai_verdict', 'ai_confidence', 'ai_reason'])

            # Send submission confirmation email
            notify_complaint_submitted(complaint)

            messages.success(
                request,
                _('✅ Complaint #%(id)s submitted and routed to %(dept)s.') % {
                    'id':   complaint.id,
                    'dept': complaint.assigned_department.name
                           if complaint.assigned_department else '—',
                }
            )
            return redirect('citizen_dashboard')
    else:
        form = ComplaintForm()

    return render(request, 'grievances/submit_complaint.html', {'form': form})


@citizen_required
def citizen_dashboard(request):
    qs = Complaint.objects.filter(citizen=request.user).select_related(
        'assigned_department', 'category', 'location'
    )
    query         = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()

    if query:
        qs = qs.filter(Q(title__icontains=query) | Q(id__icontains=query))
    if status_filter:
        qs = qs.filter(status=status_filter)

    paginator = Paginator(qs, getattr(settings, 'COMPLAINTS_PER_PAGE', 10))
    page_obj  = paginator.get_page(request.GET.get('page'))

    return render(request, 'grievances/citizen_dashboard.html', {
        'page_obj':      page_obj,
        'complaints':    page_obj.object_list,
        'query':         query,
        'status_filter': status_filter,
        'status_choices': Complaint.STATUS_CHOICES,
        'total_count':   qs.count(),
    })


@citizen_required
def complaint_detail(request, pk):
    """Citizen's full detail view with timeline & map."""
    complaint = get_object_or_404(Complaint, pk=pk, citizen=request.user)
    logs      = complaint.status_logs.select_related('changed_by').order_by('changed_at')
    return render(request, 'grievances/complaint_detail.html', {
        'complaint': complaint,
        'logs':      logs,
    })


# ─────────────────────────────────────────────────────────────
# TRANSCRIBE VOICE  (AJAX endpoint)
# ─────────────────────────────────────────────────────────────

@citizen_required
@require_POST
def transcribe_voice(request):
    """
    Receives an audio blob, saves it temporarily, returns transcription.
    Uses Web Speech API result sent from browser JS (no server-side STT needed).
    The browser already transcribes; this endpoint just stores the file.
    """
    transcript = request.POST.get('transcript', '')
    audio_file = request.FILES.get('audio')

    if not transcript and not audio_file:
        return JsonResponse({'error': 'No data received'}, status=400)

    return JsonResponse({'transcript': transcript, 'status': 'ok'})


# ─────────────────────────────────────────────────────────────
# DEPARTMENT OFFICIAL VIEWS
# ─────────────────────────────────────────────────────────────

@official_required
def department_dashboard(request):
    qs = Complaint.objects.filter(
        assigned_department=request.user.department
    ).select_related('citizen', 'category', 'location')

    query         = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()
    ai_filter     = request.GET.get('ai', '').strip()

    if query:
        qs = qs.filter(
            Q(title__icontains=query) |
            Q(id__icontains=query) |
            Q(citizen__username__icontains=query)
        )
    if status_filter:
        qs = qs.filter(status=status_filter)
    if ai_filter:
        qs = qs.filter(ai_verdict=ai_filter)

    all_dept = Complaint.objects.filter(assigned_department=request.user.department)
    summary = {
        'total':       all_dept.count(),
        'routed':      all_dept.filter(status='ROUTED').count(),
        'in_progress': all_dept.filter(status='IN_PROGRESS').count(),
        'resolved':    all_dept.filter(status='RESOLVED').count(),
        'rejected':    all_dept.filter(status='REJECTED').count(),
        'ai_flagged':  all_dept.filter(ai_verdict='FAIL').count(),
        'ai_review':   all_dept.filter(ai_verdict='REVIEW').count(),
    }

    # Map data: complaints with GPS for the dept map
    map_complaints = list(
        all_dept.filter(gps_latitude__isnull=False)
        .values('id', 'title', 'gps_latitude', 'gps_longitude',
                'status', 'category__name')
    )

    # District bar-chart data for this dept
    district_data = (
        all_dept.values('location__district')
        .annotate(total=Count('id'))
        .order_by('-total')
    )

    paginator = Paginator(qs, getattr(settings, 'COMPLAINTS_PER_PAGE', 10))
    page_obj  = paginator.get_page(request.GET.get('page'))

    return render(request, 'grievances/department_dashboard.html', {
        'page_obj':        page_obj,
        'complaints':      page_obj.object_list,
        'query':           query,
        'status_filter':   status_filter,
        'ai_filter':       ai_filter,
        'status_choices':  Complaint.STATUS_CHOICES,
        'summary':         summary,
        'map_complaints':  json.dumps(map_complaints),
        'district_data':   json.dumps(list(district_data)),
    })


@official_required
def update_complaint_status(request, pk):
    complaint = get_object_or_404(Complaint, pk=pk)

    if complaint.assigned_department != request.user.department:
        messages.error(request, _('You are not authorised to update this complaint.'))
        return redirect('department_dashboard')

    logs = complaint.status_logs.select_related('changed_by').order_by('changed_at')

    if request.method == 'POST':
        form = OfficialComplaintUpdateForm(request.POST, instance=complaint)
        if form.is_valid():
            old_status = complaint.status
            updated    = form.save()

            # Write audit log entry
            ComplaintStatusLog.objects.create(
                complaint  = updated,
                changed_by = request.user,
                old_status = old_status,
                new_status = updated.status,
                remarks    = updated.official_remarks or '',
            )

            # Notify citizen of status change
            notify_status_changed(updated)

            messages.success(
                request,
                _('Complaint #%(id)s updated to %(status)s.') % {
                    'id': pk, 'status': updated.get_status_display()
                }
            )
            return redirect('department_dashboard')
    else:
        form = OfficialComplaintUpdateForm(instance=complaint)

    # AI override form
    ai_form = AIOverrideForm()

    return render(request, 'grievances/update_complaint.html', {
        'form':      form,
        'ai_form':   ai_form,
        'complaint': complaint,
        'logs':      logs,
    })


@official_required
@require_POST
def ai_override(request, pk):
    """Official overrides AI verdict manually."""
    complaint = get_object_or_404(Complaint, pk=pk)

    if complaint.assigned_department != request.user.department:
        return JsonResponse({'error': 'Unauthorised'}, status=403)

    form = AIOverrideForm(request.POST)
    if form.is_valid():
        complaint.ai_verdict        = form.cleaned_data['ai_verdict']
        complaint.ai_override_by    = request.user
        complaint.ai_override_reason= form.cleaned_data['reason']
        complaint.save(update_fields=['ai_verdict', 'ai_override_by', 'ai_override_reason'])
        messages.success(request, _('AI verdict overridden successfully.'))

    return redirect('update_complaint', pk=pk)


# ─────────────────────────────────────────────────────────────
# ADMIN ANALYTICS VIEWS
# ─────────────────────────────────────────────────────────────

@admin_required
def admin_analytics(request):
    location_stats = (
        Location.objects
        .annotate(total_complaints=Count('complaints'))
        .filter(total_complaints__gt=0)
        .order_by('-total_complaints')[:10]
    )

    category_stats = (
        IssueCategory.objects
        .annotate(total_complaints=Count('complaints'))
        .filter(total_complaints__gt=0)
        .order_by('-total_complaints')[:10]
    )

    department_stats = Department.objects.annotate(
        total       = Count('assigned_complaints'),
        resolved    = Count('assigned_complaints', filter=Q(assigned_complaints__status='RESOLVED')),
        in_progress = Count('assigned_complaints', filter=Q(assigned_complaints__status='IN_PROGRESS')),
        rejected    = Count('assigned_complaints', filter=Q(assigned_complaints__status='REJECTED')),
        routed      = Count('assigned_complaints', filter=Q(assigned_complaints__status='ROUTED')),
    ).order_by('-total')

    total_complaints = Complaint.objects.count()
    resolved_count   = Complaint.objects.filter(status='RESOLVED').count()
    pending_count    = Complaint.objects.filter(status__in=['PENDING', 'ROUTED']).count()
    rejected_count   = Complaint.objects.filter(status='REJECTED').count()

    # Map data: ALL complaints with GPS
    all_map = list(
        Complaint.objects
        .filter(gps_latitude__isnull=False)
        .values('id', 'title', 'gps_latitude', 'gps_longitude',
                'status', 'category__name', 'assigned_department__name')
    )

    # District heatmap data for Chart.js
    district_chart = list(
        Location.objects
        .annotate(total=Count('complaints'))
        .filter(total__gt=0)
        .values('district', 'total')
        .order_by('-total')[:14]
    )

    # Department bar chart
    dept_chart = list(
        department_stats.filter(total__gt=0)
        .values('name', 'total', 'resolved', 'in_progress', 'rejected')
    )

    return render(request, 'grievances/admin_analytics.html', {
        'location_stats':   location_stats,
        'category_stats':   category_stats,
        'department_stats': department_stats,
        'total_complaints': total_complaints,
        'resolved_count':   resolved_count,
        'pending_count':    pending_count,
        'rejected_count':   rejected_count,
        'all_map':          json.dumps(all_map),
        'district_chart':   json.dumps(district_chart),
        'dept_chart':       json.dumps(dept_chart),
    })


@admin_required
def export_complaints_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="grievance_export.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'ID', 'Title', 'Status', 'Category', 'Department',
        'District', 'State', 'Pincode',
        'GPS Latitude', 'GPS Longitude',
        'AI Verdict', 'AI Confidence',
        'Has Voice', 'Citizen', 'Submitted', 'Updated', 'Remarks',
    ])

    for c in Complaint.objects.select_related(
        'citizen', 'category', 'assigned_department', 'location'
    ).order_by('-created_at'):
        writer.writerow([
            c.id, c.title, c.get_status_display(),
            c.category.name if c.category else '',
            c.assigned_department.name if c.assigned_department else '',
            c.location.district if c.location else '',
            c.location.state    if c.location else '',
            c.location.pincode  if c.location else '',
            c.gps_latitude  or '',
            c.gps_longitude or '',
            c.ai_verdict, c.ai_confidence or '',
            'Yes' if c.voice_recording else 'No',
            c.citizen.username,
            c.created_at.strftime('%Y-%m-%d %H:%M'),
            c.updated_at.strftime('%Y-%m-%d %H:%M'),
            c.official_remarks or '',
        ])

    return response
