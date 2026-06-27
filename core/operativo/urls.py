from django.urls import path

from . import views

app_name = "operativo"

urlpatterns = [
    path("categorias/", views.CategoriaProductoListView.as_view(), name="categoria_list"),
    path("categorias/nueva/", views.CategoriaProductoCreateView.as_view(), name="categoria_create"),
    path("productos/", views.ProductoListView.as_view(), name="producto_list"),
    path("productos/nuevo/", views.ProductoCreateView.as_view(), name="producto_create"),
    path("lotes/", views.LoteListView.as_view(), name="lote_list"),
    path("lotes/nuevo/", views.LoteCreateView.as_view(), name="lote_create"),
    path("piezas/", views.PiezaListView.as_view(), name="pieza_list"),
    path("movimientos/", views.MovimientoStockListView.as_view(), name="movimiento_list"),
]
