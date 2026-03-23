from django.contrib import admin
from django.utils.html import format_html
from .models import Department, Location, IssueCategory, Complaint, ComplaintStatusLog


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display  = ('name', 'description')
    search_fields = ('name',)


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display  = ('district', 'state', 'pincode', 'latitude', 'longitude')
    list_filter   = ('state',)
    search_fields = ('district', 'state', 'pincode')


@admin.register(IssueCategory)
class IssueCategoryAdmin(admin.ModelAdmin):
    list_display  = ('name', 'department')
    list_filter   = ('department',)
    search_fields = ('name',)


class StatusLogInline(admin.TabularInline):
    model          = ComplaintStatusLog
    extra          = 0
    readonly_fields = ('changed_by', 'old_status', 'new_status', 'remarks', 'changed_at')
    can_delete     = False


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display  = (
        'id', 'title', 'citizen', 'assigned_department',
        'status_badge', 'ai_badge', 'has_gps_icon', 'has_voice_icon', 'created_at'
    )
    list_filter   = ('status', 'ai_verdict', 'assigned_department', 'category', 'location__state')
    search_fields = ('title', 'citizen__username', 'location__pincode', 'id')
    readonly_fields = (
        'created_at', 'updated_at',
        'ai_verdict', 'ai_confidence', 'ai_reason',
        'ai_override_by', 'ai_override_reason',
        'gps_latitude', 'gps_longitude', 'gps_accuracy',
    )
    inlines       = [StatusLogInline]
    date_hierarchy = 'created_at'

    def status_badge(self, obj):
        colors = {
            'PENDING': 'secondary', 'ROUTED': 'info',
            'IN_PROGRESS': 'warning', 'RESOLVED': 'success', 'REJECTED': 'danger'
        }
        c = colors.get(obj.status, 'secondary')
        return format_html(
            '<span class="badge text-bg-{}">{}</span>', c, obj.get_status_display()
        )
    status_badge.short_description = 'Status'

    def ai_badge(self, obj):
        icons = {'PASS': '✅', 'FAIL': '❌', 'REVIEW': '⚠️', 'PENDING': '—'}
        return format_html('{} {}', icons.get(obj.ai_verdict, '—'), obj.ai_verdict)
    ai_badge.short_description = 'AI'

    def has_gps_icon(self, obj):
        return format_html('📍') if obj.has_gps else '—'
    has_gps_icon.short_description = 'GPS'

    def has_voice_icon(self, obj):
        return format_html('🎙️') if obj.voice_recording else '—'
    has_voice_icon.short_description = 'Voice'


@admin.register(ComplaintStatusLog)
class ComplaintStatusLogAdmin(admin.ModelAdmin):
    list_display  = ('complaint', 'old_status', 'new_status', 'changed_by', 'changed_at')
    list_filter   = ('new_status',)
    readonly_fields = ('complaint', 'changed_by', 'old_status', 'new_status', 'remarks', 'changed_at')
    search_fields = ('complaint__id', 'changed_by__username')
