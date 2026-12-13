from django.urls import path

from . import views

urlpatterns = [
    path("today", views.TodayView.as_view()),
    path("plays", views.StartPlayView.as_view()),
    path("plays/<uuid:play_id>/rounds/<int:n>/open", views.OpenRoundView.as_view()),
    path("plays/<uuid:play_id>/rounds/<int:n>/answer", views.AnswerView.as_view()),
    path("plays/<uuid:play_id>/rounds/<int:n>/timeout", views.TimeoutView.as_view()),
    path("plays/<uuid:play_id>/results", views.ResultsView.as_view()),
    path("leaderboards", views.LeaderboardView.as_view()),
    path("invite", views.InviteView.as_view()),
    path("schools", views.SchoolSearchView.as_view()),
    path("signup", views.SignupView.as_view()),
    path("login", views.LoginRequestView.as_view()),
    path("login/<str:token>", views.login_link),
]
