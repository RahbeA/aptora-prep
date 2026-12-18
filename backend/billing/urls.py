from django.urls import path

from . import views

urlpatterns = [
    path("", views.BillingView.as_view()),
    path("checkout/", views.CheckoutView.as_view()),
    path("portal/", views.PortalView.as_view()),
    path("webhook/", views.WebhookView.as_view()),
    path("ask/", views.AskView.as_view()),
    path("pay/<str:token>/", views.PayPreviewView.as_view()),
    path("pay/<str:token>/checkout/", views.PayCheckoutView.as_view()),
]
