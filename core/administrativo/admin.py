from django.contrib import admin

from .models import (
    AplicacionCobranza,
    AplicacionPago,
    Cobranza,
    CuentaCorriente,
    DetalleFactura,
    Factura,
    Pago,
    TipoComprobante,
)


@admin.register(TipoComprobante)
class TipoComprobanteAdmin(admin.ModelAdmin):
    list_display = ("codigo", "descripcion", "letra", "tipo_operacion", "es_nota_credito")
    list_filter = ("tipo_operacion", "letra", "es_nota_credito")


class DetalleFacturaInline(admin.TabularInline):
    model = DetalleFactura
    extra = 1


@admin.register(Factura)
class FacturaAdmin(admin.ModelAdmin):
    list_display = ("tipo_comprobante", "numero", "fecha", "tipo_operacion", "cliente", "proveedor", "total")
    list_filter = ("tipo_operacion", "tipo_comprobante", "sucursal")
    search_fields = ("numero", "cliente__nombre", "proveedor__nombre")
    inlines = [DetalleFacturaInline]


@admin.register(CuentaCorriente)
class CuentaCorrienteAdmin(admin.ModelAdmin):
    list_display = ("cliente", "limite_credito", "saldo", "disponible")
    search_fields = ("cliente__nombre",)


class AplicacionCobranzaInline(admin.TabularInline):
    model = AplicacionCobranza
    extra = 1


@admin.register(Cobranza)
class CobranzaAdmin(admin.ModelAdmin):
    list_display = ("cliente", "fecha", "monto_total", "medio_cobro")
    list_filter = ("medio_cobro",)
    search_fields = ("cliente__nombre", "referencia")
    inlines = [AplicacionCobranzaInline]


class AplicacionPagoInline(admin.TabularInline):
    model = AplicacionPago
    extra = 1


@admin.register(Pago)
class PagoAdmin(admin.ModelAdmin):
    list_display = ("proveedor", "fecha", "monto_total", "medio_pago")
    list_filter = ("medio_pago",)
    search_fields = ("proveedor__nombre", "referencia")
    inlines = [AplicacionPagoInline]
