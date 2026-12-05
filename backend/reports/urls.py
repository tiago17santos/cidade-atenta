from django.urls import path

from reports.views import ReportDetailView, ReportListCreateView

urlpatterns = [
    path("reports/", ReportListCreateView.as_view()),
    path("reports/<str:report_id>/", ReportDetailView.as_view()),
]