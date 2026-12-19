# Copyright 2026 UW-IT, University of Washington
# SPDX-License-Identifier: Apache-2.0


from django.conf import settings
from django.urls import re_path
from django.views.generic import TemplateView

from compass.admin import admin_site
from compass.views.api.access_group import AccessGroupView
from compass.views.api.adviser import AdviserCaseloadView, AdviserCheckInsView
from compass.views.api.affiliation import AffiliationsView
from compass.views.api.analytics import PredictionAnalytics
from compass.views.api.contact import (
    ContactMethodsView,
    ContactOMADView,
    ContactTopicsView,
    ContactTypesView,
    ContactView,
)
from compass.views.api.eligibility import EligibilityView
from compass.views.api.photo import PhotoView
from compass.views.api.settings import SettingsView
from compass.views.api.special_program import SpecialProgramView
from compass.views.api.student import (
    ICEligibilityView,
    StudentAffiliationsImportView,
    StudentAffiliationsView,
    StudentContactsView,
    StudentCourseAnalyticsView,
    StudentEligibilityView,
    StudentSchedulesView,
    StudentSearchView,
    StudentSigninAnalyticsView,
    StudentTranscriptsView,
    StudentView,
    StudentVisitsView,
)
from compass.views.api.support import SupportView
from compass.views.api.user_prefs import UserPreferenceView
from compass.views.api.visit import (
    ActiveICVisitListView,
    ExternalStudentVisitView,
    ICVisitCreateView,
    ICVisitFileView,
    ICVisitOptionsView,
    ICVisitUpdateView,
    VisitCatalogView,
    VisitOMADView,
    VisitSearchView,
)
from compass.views.pages import LandingView
from compass.views.support.contact import (
    OMADContactAdminView,
    OMADContactDataView,
)
from compass.views.support.retention import (
    RetentionAdminDataView,
    RetentionAdminView,
    RetentionLoadFromFile,
    RetentionManageView,
    RetentionReloadAlertsView,
)

# start with an empty url array
urlpatterns = []

# add debug routes for developing error pages
if settings.DEBUG:
    urlpatterns += [
        re_path(
            r"^500$",
            TemplateView.as_view(template_name="500.html"),
            name="500_response",
        ),
        re_path(
            r"^404$",
            TemplateView.as_view(template_name="404.html"),
            name="404_response",
        ),
        re_path(
            r"^403$",
            TemplateView.as_view(template_name="403.html"),
            name="403_response",
        ),
    ]

urlpatterns += [
    re_path(r"^robots\.txt$", TemplateView.as_view(
        template_name="robots.txt", content_type="text/plain")),
    re_path(r"^admin", admin_site.urls),
    re_path(
        r"^support/omad_contact/$",
        OMADContactAdminView.as_view(),
        name="omad_contact_admin",
    ),
    re_path(
        r"^support/retention_admin/$",
        RetentionAdminView.as_view(),
        name="retention_admin",
    ),
    re_path(
        r"^unauthorized-user$",
        TemplateView.as_view(template_name="unauthorized-user.html"),
        name="unauthorized_user",
    ),
    re_path(
        r"^api/internal/search$",
        StudentSearchView.as_view(),
        name="student_search_view",
    ),
    re_path(
        r"^api/internal/student/(?P<identifier>[-@:\w]+)/$",
        StudentView.as_view(),
        name="student_view",
    ),
    re_path(
        r"^api/internal/student/(?P<uwregid>[a-fA-F0-9]{32})/schedules/$",
        StudentSchedulesView.as_view(),
        name="student_schedules_view",
    ),
    re_path(
        r"^api/internal/student/(?P<uwregid>[a-fA-F0-9]{32})/transcripts/$",
        StudentTranscriptsView.as_view(),
        name="student_transcripts_view",
    ),
    re_path(
        r"^api/internal/student/(?P<systemkey>[\w]+)/contacts/$",
        StudentContactsView.as_view(),
        name="student_contacts_view",
    ),
    re_path(
        r"^api/internal/student/(?P<systemkey>[\w]+)/affiliations/$",
        StudentAffiliationsView.as_view(),
        name="student_affiliations_view",
    ),
    re_path(
        r"^api/internal/student/affiliations/(?P<affiliation_id>[\w]+)/import/$",
        StudentAffiliationsImportView.as_view(),
        name="student_affiliations_import_view",
    ),
    re_path(
        r"^api/internal/student/(?P<systemkey>[\w]+)"
        r"/affiliations/(?P<affiliation_id>[\w]+)/$",
        StudentAffiliationsView.as_view(),
        name="student_affiliation_view",
    ),
    re_path(
        r"^api/internal/student/(?P<systemkey>[\w]+)/visits/$",
        StudentVisitsView.as_view(),
        name="student_visits_view",
    ),
    re_path(
        r"^api/internal/student/(?P<systemkey>[\w]+)/eligibility/$",
        StudentEligibilityView.as_view(),
        name="student_eligibility_view",
    ),
    re_path(
        r"^api/internal/student/(?P<systemkey>[\w]+)/special_program/$",
        SpecialProgramView.as_view(),
        name="special_program_view"
    ),
    re_path(
        r"^api/internal/student/(?P<uwnetid>\w+)/signin_analytics/",
        StudentSigninAnalyticsView.as_view(),
        name="student_signin_analytics_view"
    ),
    re_path(
        r"^api/internal/student/(?P<uwnetid>\w+)/course_analytics/"
        r"(?P<year>\w+)/(?P<quarter>\w+)/(?P<course_id>[\w\s]+)/$",
        StudentCourseAnalyticsView.as_view(),
        name="student_course_analytics_view"
    ),
    re_path(
        r"^api/internal/eligibility/",
        EligibilityView.as_view(),
        name="eligibility_view"
    ),
    re_path(
        r"^api/internal/accessgroup/(?P<access_group_id>[\w]+)/settings/"
        r"(?P<setting_type>[\w]+)/$",
        SettingsView.as_view(),
    ),
    re_path((r"^api/internal/accessgroup/affiliations/$"),
            AffiliationsView.as_view(),
            name="access_group_affiliations"
    ),
    re_path(r"^api/internal/accessgroup/$",
            AccessGroupView.as_view(),
            name="access_group_view"
    ),
    re_path(r"^api/internal/contact/topics/$", ContactTopicsView.as_view()),
    re_path(r"^api/internal/contact/types/$", ContactTypesView.as_view()),
    re_path(r"^api/internal/contact/methods/$", ContactMethodsView.as_view()),
    re_path(r"^api/internal/contact/(?P<contactid>[\w]+)/$",
            ContactView.as_view(),
            name="contact_edit_view"),
    re_path(r"^api/internal/contact/$",
            ContactView.as_view(),
            name="contact_create_view"),
    re_path(r"^api/internal/contact/$",  ContactView.as_view()),
    re_path(
        r"^api/internal/adviser/(?P<adviser_netid>[\w]+)/checkins$",
        AdviserCheckInsView.as_view(),
        name="adviser_checkins",
    ),
    re_path(
        r"^api/internal/adviser/(?P<adviser_netid>[\w]+)/caseload/$",
        AdviserCaseloadView.as_view(),
        name="adviser_caseload",
    ),
    re_path(
        r"^api/internal/photo/(?P<uwregid>[a-fA-F0-9]{32})/"
        r"(?P<photo_key>[a-zA-Z0-9]{16})/$",
        PhotoView.as_view(),
        name="photo",
    ),
    re_path(
        r"^api/internal/support/omad_contact/$",
        OMADContactDataView.as_view(),
        name="omad_contact_admin_data",
    ),
    re_path(
        r"^api/internal/support/retention_admin/$",
        RetentionAdminDataView.as_view(),
        name="retention_admin_data",
    ),
    re_path(
        r"^api/internal/support/retention_admin/manage/(?P<import_id>[\w]+)/$",
        RetentionManageView.as_view(),
        name="retention_admin_manage",
    ),
    re_path(
        r"^api/internal/support/retention_admin/reload_alerts/$",
        RetentionReloadAlertsView.as_view(),
        name="retention_alert_reload",
    ),
    re_path(
        r"^api/internal/support/retention_admin/"
        r"file/(?P<week_string>[\w-]+)/$",
        RetentionLoadFromFile.as_view(),
        name="retention_reload_file",
    ),
    re_path(
        r"^api/internal/support/$",
        SupportView.as_view(),
    ),
    re_path(
        r"^api/internal/userprefs/$",
        UserPreferenceView.as_view(),
        name="user_preference_view",
    ),
    re_path(
        r"^api/internal/visits/active_visits/$",
        ActiveICVisitListView.as_view(),
        name="active_ic_visit_list",
    ),
    re_path(
        r"^api/internal/visits/search/(?P<identifier>[-@:\w]+)/$",
        VisitSearchView.as_view(),
        name="visit_search_view",
    ),
    re_path(
        r'^api/internal/visit_options/(?P<uwregid>[\w]+)/$',
        ICVisitOptionsView.as_view(),
        name='ic_visit_options_view'
    ),
    re_path(
        r"^api/internal/visits/create/$",
        ICVisitCreateView.as_view(),
        name="ic_visit_create_view"
    ),
    re_path(
        r"^api/internal/visits/update/(?P<visit_id>[\w]+)/$",
        ICVisitUpdateView.as_view(),
        name="ic_visit_update_view"
    ),
    re_path(
        r"^api/internal/visits/file/$",
        ICVisitFileView.as_view(),
        name="ic_visit_file_view"
    ),
    re_path(
        r"^api/v1/contact/omad/$",
        ContactOMADView.as_view(),
        name="contact_omad"
    ),
    re_path(
        r"^api/v1/visit/omad",
        VisitOMADView.as_view(),
        name="visit_omad"
    ),
    re_path(
        r"^api/v1/visit/catalog/?$",
        VisitCatalogView.as_view(),
        name="visit_catalog"
    ),
    re_path(
        r"^api/v1/visit/eligibility/(?P<systemkey>[\w]+)/$",
        ICEligibilityView.as_view(),
        name="ic_eligibility"
    ),
    re_path(
        r"^api/v1/visit/external_student/(?P<identifier>[-@:\w]+)/$",
        ExternalStudentVisitView.as_view(),
        name="external_student_visit_view"
    ),
    re_path(
        r"^api/v1/analytics/predictions/$",
        PredictionAnalytics.as_view(),
        name="prediction_analytics_view"
    ),
    # vue-router paths
    re_path(
        r"^(checkins|student|caseload|reports|affiliations|ic-dashboard).*$",
        LandingView.as_view()
    ),
    # default landing
    re_path(r"^$", LandingView.as_view(), name="index"),
]
