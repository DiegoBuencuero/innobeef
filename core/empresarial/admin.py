from django.contrib import admin

from .models import CondicionIVA, Perfil, Sucursal, Usuario


@admin.register(Sucursal)
class SucursalAdmin(admin.ModelAdmin):
    list_display = ("nombre", "tipo", "activa")
    list_filter = ("tipo", "activa")
    search_fields = ("nombre",)


@admin.register(CondicionIVA)
class CondicionIVAAdmin(admin.ModelAdmin):
    list_display = ("codigo", "descripcion")


@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ("nombre",)


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ("user", "sucursal", "perfil", "activo")
    list_filter = ("sucursal", "perfil", "activo")
    search_fields = ("user__username", "user__first_name", "user__last_name")
