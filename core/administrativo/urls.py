from django.urls import path

from . import views

app_name = "administrativo"

urlpatterns = [
    path("", views.AdministrativoHomeView.as_view(), name="home"),
    path("facturas/<str:tipo_operacion>/", views.FacturaListView.as_view(), name="factura_list"),
    path("facturas/<str:tipo_operacion>/nueva/", views.FacturaCreateView.as_view(), name="factura_create"),
    path("cobranzas/", views.CobranzaListView.as_view(), name="cobranza_list"),
    path("cobranzas/nueva/", views.CobranzaCreateView.as_view(), name="cobranza_create"),
    path("pagos/", views.PagoListView.as_view(), name="pago_list"),
    path("pagos/nuevo/", views.PagoCreateView.as_view(), name="pago_create"),
]
