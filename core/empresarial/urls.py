from django.urls import path

from . import views

app_name = "empresarial"

urlpatterns = [
    path("sucursales/", views.SucursalListView.as_view(), name="sucursal_list"),
    path("sucursales/nueva/", views.SucursalCreateView.as_view(), name="sucursal_create"),
]
