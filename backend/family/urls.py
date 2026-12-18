from django.urls import path

from . import views

urlpatterns = [
    # Parent side
    path("students/", views.StudentsView.as_view()),
    path("invites/", views.InviteView.as_view()),
    path("code/", views.CodeView.as_view()),
    path("invites/<int:pk>/", views.InviteDetailView.as_view()),
    path("invites/<int:pk>/<str:action>/", views.InviteActionView.as_view()),
    path("students/<int:pk>/overview/", views.OverviewView.as_view()),
    path("students/<int:pk>/detail/", views.DetailView.as_view()),
    path("students/<int:pk>/reports/", views.ReportsView.as_view()),
    path("students/<int:pk>/ask/", views.AskView.as_view()),
    path("students/<int:pk>/remove/", views.RemoveView.as_view()),
    # Student side
    path("parents/", views.ParentsView.as_view()),
    path("join/", views.JoinView.as_view()),
    path("parents/<int:pk>/<str:action>/", views.ParentActionView.as_view()),
]
