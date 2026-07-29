from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views

from cases import views

urlpatterns = [
    # Admin
    path("admin/", admin.site.urls),

    # Authentication
    path(
        "login/",
        auth_views.LoginView.as_view(template_name="login.html"),
        name="login",
    ),
    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout",
    ),

    # Dashboard
    path("", views.home, name="home"),

    # Cases
    path("cases/", views.case_list, name="case_list"),
    path("cases/add/", views.add_case, name="add_case"),
    path("cases/edit/<int:id>/", views.edit_case, name="edit_case"),
    path("cases/delete/<int:id>/", views.delete_case, name="delete_case"),
    path("cases/<int:id>/", views.case_detail, name="case_detail"),

    # Hearings
    path("hearings/", views.hearing_list, name="hearing_list"),
    path("hearings/add/", views.add_hearing, name="add_hearing"),

    # Documents
    path(
        "cases/<int:id>/upload-document/",
        views.upload_document,
        name="upload_document",
    ),

    path("reports/", views.reports, name="reports"),

    path(
    "reports/all-cases/",
    views.all_cases_report,
    name="all_cases_report"
    ),

    path(
    "reports/all-cases/pdf/",
    views.all_cases_pdf,
    name="all_cases_pdf",
    ),

    path(
    "reports/all-cases/excel/",
    views.all_cases_excel,
    name="all_cases_excel",
    ),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)