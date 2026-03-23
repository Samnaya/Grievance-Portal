from django.urls import path
from . import views

urlpatterns = [
    # Citizen
    path('submit/',                           views.submit_complaint,        name='submit_complaint'),
    path('my-complaints/',                    views.citizen_dashboard,       name='citizen_dashboard'),
    path('my-complaints/<int:pk>/',           views.complaint_detail,        name='complaint_detail'),
    path('transcribe/',                       views.transcribe_voice,        name='transcribe_voice'),

    # Department Official
    path('department/inbox/',                           views.department_dashboard,     name='department_dashboard'),
    path('department/complaint/<int:pk>/update/',       views.update_complaint_status,  name='update_complaint'),
    path('department/complaint/<int:pk>/ai-override/',  views.ai_override,              name='ai_override'),

    # Admin
    path('analytics/',              views.admin_analytics,       name='admin_analytics'),
    path('analytics/export-csv/',   views.export_complaints_csv, name='export_csv'),
]
