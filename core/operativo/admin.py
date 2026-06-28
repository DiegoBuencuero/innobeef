from django.contrib import admin

from .models import (
    CategoriaProducto,
    ComponenteProducto,
    Composicion,
    ComposicionCorte,
    Corte,
    Lote,
    MovimientoStock,
    Pieza,
    Producto,
    TipoGanado,
    TipoProducto,
)


@admin.register(CategoriaProducto)
class CategoriaProductoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "descripcion")
    search_fields = ("nombre",)


@admin.register(TipoProducto)
class TipoProductoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "descripcion", "activo")
    list_filter = ("activo",)
    search_fields = ("nombre",)


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "tipo_producto", "estructura", "activo")
    list_filter = ("tipo_producto", "estructura", "activo")
    search_fields = ("nombre",)


@admin.register(Lote)
class LoteAdmin(admin.ModelAdmin):
    list_display = ("codigo", "sucursal_origen", "fecha_ingreso")
    list_filter = ("sucursal_origen",)
    search_fields = ("codigo",)


@admin.register(Pieza)
class PiezaAdmin(admin.ModelAdmin):
    list_display = ("codigo", "producto", "lote", "sucursal_actual", "estado", "peso")
    list_filter = ("estado", "sucursal_actual", "producto__tipo_producto")
    search_fields = ("codigo",)


@admin.register(MovimientoStock)
class MovimientoStockAdmin(admin.ModelAdmin):
    list_display = ("fecha", "tipo", "pieza", "sucursal", "peso")
    list_filter = ("tipo", "sucursal")
    search_fields = ("pieza__codigo", "referencia")


@admin.register(TipoGanado)
class TipoGanadoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "especie", "activo")
    list_filter = ("activo",)
    search_fields = ("nombre",)


@admin.register(Corte)
class CorteAdmin(admin.ModelAdmin):
    list_display = ("nombre", "activo")
    list_filter = ("activo",)
    search_fields = ("nombre",)


@admin.register(Composicion)
class ComposicionAdmin(admin.ModelAdmin):
    list_display = ("nombre", "tipo_ganado", "peso_promedio", "activo")
    list_filter = ("tipo_ganado", "activo")
    search_fields = ("nombre",)


@admin.register(ComposicionCorte)
class ComposicionCorteAdmin(admin.ModelAdmin):
    list_display = ("composicion", "corte", "porcentaje", "peso_estimado")
    list_filter = ("composicion", "corte")
    search_fields = ("composicion__nombre", "corte__nombre")


@admin.register(ComponenteProducto)
class ComponenteProductoAdmin(admin.ModelAdmin):
    list_display = ("producto_compuesto", "producto_simple", "cantidad")
    list_filter = ("producto_compuesto",)
    search_fields = ("producto_compuesto__nombre", "producto_simple__nombre")
