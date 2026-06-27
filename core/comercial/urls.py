from django.urls import path

from .views import ComercialHomeView

app_name = "comercial"

urlpatterns = [
    path("", ComercialHomeView.as_view(), name="home"),
]
