from django.urls import path

from . import views

app_name = "operativo"

urlpatterns = [
    path("categorias/", views.CategoriaProductoListView.as_view(), name="categoria_list"),
    path("categorias/nueva/", views.CategoriaProductoCreateView.as_view(), name="categoria_create"),
    path("cortes/", views.CorteListView.as_view(), name="corte_list"),
    path("cortes/nuevo/", views.CorteCreateView.as_view(), name="corte_create"),
    path("cortes/<int:pk>/editar/", views.CorteUpdateView.as_view(), name="corte_update"),
    path("cortes/<int:pk>/eliminar/", views.CorteDeleteView.as_view(), name="corte_delete"),
    path("productos/", views.ProductoListView.as_view(), name="producto_list"),
    path("productos/nuevo/", views.ProductoCreateView.as_view(), name="producto_create"),
    path("productos/<int:pk>/editar/", views.ProductoUpdateView.as_view(), name="producto_update"),
    path("productos/<int:pk>/eliminar/", views.ProductoDeleteView.as_view(), name="producto_delete"),
    path("compras/", views.CompraListView.as_view(), name="compra_list"),
    path("compras/nueva/", views.CompraCreateView.as_view(), name="compra_create"),
    path("compras/<int:pk>/editar/", views.CompraUpdateView.as_view(), name="compra_update"),
    path("compras/<int:pk>/eliminar/", views.CompraDeleteView.as_view(), name="compra_delete"),
    path("lotes/", views.LoteListView.as_view(), name="lote_list"),
    path("lotes/nuevo/", views.LoteCreateView.as_view(), name="lote_create"),
    path("piezas/", views.PiezaListView.as_view(), name="pieza_list"),
    path("movimientos/", views.MovimientoStockListView.as_view(), name="movimiento_list"),
    path("configuracion/", views.ConfiguracionView.as_view(), name="configuracion"),
    path("api/categorias-por-tipo/", views.ObtenerCategoriasView.as_view(), name="obtener_categorias"),
    path("api/cortes-por-ganado/", views.ObtenerCortesView.as_view(), name="obtener_cortes"),
    path("api/unidad-producto/", views.ObtenerUnidadProductoView.as_view(), name="obtener_unidad_producto"),
]
