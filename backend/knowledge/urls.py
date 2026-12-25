from django.urls import path

from . import views

urlpatterns = [
    path("events/", views.EventsView.as_view()),
    path("state/", views.StateView.as_view()),
    path("behaviors/", views.BehaviorView.as_view()),
    path("predicted-score/", views.PredictedScoreView.as_view()),
    path("next-up/", views.NextUpView.as_view()),
    path("plan/", views.PlanView.as_view()),
    path("dx-priorities/<int:attempt_id>/", views.DxPrioritiesView.as_view()),
    path("ops/item-stats/", views.ItemStatsView.as_view()),
]
