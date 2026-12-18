from django.urls import path

from . import views

urlpatterns = [
    path("events/", views.EventsView.as_view()),
    path("state/", views.StateView.as_view()),
]
