from django.urls import path

from .views import AdministrativoHomeView

app_name = "administrativo"

urlpatterns = [
    path("", AdministrativoHomeView.as_view(), name="home"),
]
