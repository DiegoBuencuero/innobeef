from django.contrib import admin

from .models import CategoriaProducto, Lote, MovimientoStock, Pieza, Producto


@admin.register(CategoriaProducto)
class CategoriaProductoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "descripcion")
    search_fields = ("nombre",)


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("sku", "nombre", "tipo", "categoria", "unidad_medida", "activo")
    list_filter = ("tipo", "categoria", "activo")
    search_fields = ("sku", "nombre")


@admin.register(Lote)
class LoteAdmin(admin.ModelAdmin):
    list_display = ("codigo", "sucursal_origen", "fecha_ingreso")
    list_filter = ("sucursal_origen",)
    search_fields = ("codigo",)


@admin.register(Pieza)
class PiezaAdmin(admin.ModelAdmin):
    list_display = ("codigo", "producto", "lote", "sucursal_actual", "estado", "peso")
    list_filter = ("estado", "sucursal_actual", "producto__tipo")
    search_fields = ("codigo",)


@admin.register(MovimientoStock)
class MovimientoStockAdmin(admin.ModelAdmin):
    list_display = ("fecha", "tipo", "pieza", "sucursal", "peso")
    list_filter = ("tipo", "sucursal")
    search_fields = ("pieza__codigo", "referencia")
