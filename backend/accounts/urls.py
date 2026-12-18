from django.urls import path

from . import views

urlpatterns = [
    path("me/", views.MeView.as_view()),
    path("signup/", views.SignupView.as_view()),
    path("login/", views.LoginView.as_view()),
    path("logout/", views.LogoutView.as_view()),
    path("providers/", views.ProvidersView.as_view()),
    path("google/", views.GoogleView.as_view()),
    path("google/link/", views.GoogleLinkView.as_view()),
    path("google/unlink/", views.GoogleUnlinkView.as_view()),
    path("details/", views.DetailsView.as_view()),
    path("verify/", views.VerifyView.as_view()),
    path("verify/resend/", views.ResendView.as_view()),
    path("password/forgot/", views.ForgotView.as_view()),
    path("password/reset/check/", views.ResetCheckView.as_view()),
    path("password/reset/", views.ResetView.as_view()),
    path("password/change/", views.PasswordChangeView.as_view()),
    path("account/", views.AccountView.as_view()),
    path("account/delete/", views.DeleteAccountView.as_view()),
    path("prefs/", views.PrefsView.as_view()),
    path("export/", views.ExportView.as_view()),
    path("notifications/", views.NotificationsView.as_view()),
    path("notifications/read/", views.NotificationsReadView.as_view()),
    path("notifications/count/", views.NotificationsCountView.as_view()),
]
