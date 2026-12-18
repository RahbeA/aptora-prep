from django.urls import path

from . import admin_views as a, auth_views as auth, content as c, control_views as ctl, database as db, publish_queue as pq, views as v

urlpatterns = [
    # Sign-in and invites
    path("auth/login/", auth.LoginView.as_view()),
    path("auth/logout/", auth.LogoutView.as_view()),
    path("auth/me/", auth.MeView.as_view()),
    path("auth/invite/", auth.AcceptInviteView.as_view()),
    # Settings (own account)
    path("settings/profile/", auth.ProfileView.as_view()),
    path("settings/email/", auth.EmailChangeView.as_view()),
    path("settings/email/confirm/", auth.EmailConfirmView.as_view()),
    path("settings/password/", auth.PasswordView.as_view()),
    path("settings/2fa/<str:step>/", auth.TwoFactorView.as_view()),
    path("settings/sessions/", auth.SessionsView.as_view()),
    path("settings/sessions/<int:pk>/revoke/", auth.SessionRevokeView.as_view()),
    # Analytics and search
    path("analytics/", v.AnalyticsView.as_view()),
    path("search/", v.GlobalSearchView.as_view()),
    # Database
    path("db/tables/", db.TablesView.as_view()),
    path("db/reveal/", db.RevealView.as_view()),
    path("db/users/<int:pk>/", db.UserDetailView.as_view()),
    path("db/<str:table>/", db.TableView.as_view()),
    path("db/<str:table>/<int:pk>/", db.RowView.as_view()),
    # Content
    path("content/forms/", c.FormsView.as_view()),
    path("content/tree/", c.TreeView.as_view()),
    path("content/lists/", c.SkillsListView.as_view()),
    path("content/search/", c.ContentSearchView.as_view()),
    path("content/new/", c.NewItemView.as_view()),
    path("content/bulk/", c.BulkView.as_view()),
    path("content/lesson/<str:key>/status/", c.LessonStatusView.as_view()),
    path("content/<str:kind>/<str:key>/", c.ItemView.as_view()),
    path("content/<str:kind>/<str:key>/<str:action>/", c.ItemActionView.as_view()),
    # Publish queue (course-map drafts, one unit at a time)
    path("publish-queue/", pq.QueueView.as_view()),
    path("publish-queue/<str:unit>/", pq.UnitView.as_view()),
    path("publish-queue/<str:unit>/<str:action>/", pq.UnitActionView.as_view()),
    # Audit
    path("audit/", a.AuditView.as_view()),
    path("audit/<int:pk>/pin/", a.AuditPinView.as_view()),
    path("audit/searches/", a.SavedSearchView.as_view()),
    path("audit/searches/<int:pk>/delete/", a.SavedSearchDeleteView.as_view()),
    # Control
    path("control/", ctl.ControlView.as_view()),
    path("control/flags/", ctl.FlagsView.as_view()),
    path("control/users/", ctl.UserSearchView.as_view()),
    path("control/users/<int:pk>/<str:action>/", ctl.UserActionView.as_view()),
    path("control/jobs/", ctl.JobsView.as_view()),
    path("control/health/", ctl.HealthView.as_view()),
    path("control/tutor-test/", ctl.TutorTestView.as_view()),
    # Admins
    path("admins/", a.AdminsView.as_view()),
    path("admins/invite/", a.InviteView.as_view()),
    path("admins/invites/<int:pk>/<str:action>/", a.InviteActionView.as_view()),
    path("admins/<int:pk>/<str:action>/", a.AdminActionView.as_view()),
]
