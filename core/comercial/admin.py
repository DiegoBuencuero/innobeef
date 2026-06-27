from django.contrib import admin

from .models import Cliente, Proveedor


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ("nombre", "documento", "condicion_iva", "telefono", "activo")
    list_filter = ("condicion_iva", "activo")
    search_fields = ("nombre", "documento")


@admin.register(Proveedor)
class ProveedorAdmin(admin.ModelAdmin):
    list_display = ("nombre", "documento", "condicion_iva", "telefono", "activo")
    list_filter = ("condicion_iva", "activo")
    search_fields = ("nombre", "documento")
