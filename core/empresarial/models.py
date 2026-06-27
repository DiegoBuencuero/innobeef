from django.conf import settings
from django.db import models


class Sucursal(models.Model):
    class Tipo(models.TextChoices):
        MATRIZ = "matriz", "Planta Matriz"
        SUCURSAL = "sucursal", "Sucursal"

    nombre = models.CharField(max_length=100)
    tipo = models.CharField(max_length=10, choices=Tipo.choices, default=Tipo.SUCURSAL)
    direccion = models.CharField(max_length=255, blank=True)
    activa = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Sucursal"
        verbose_name_plural = "Sucursales"
        ordering = ["tipo", "nombre"]

    def __str__(self):
        return self.nombre


class CondicionIVA(models.Model):
    """Perfil tributario (AFIP/ARCA): determina qué letra de comprobante
    corresponde emitir al facturar a un cliente o recibir de un proveedor."""

    codigo = models.CharField(max_length=10, unique=True)  # RI, CF, MT, EX...
    descripcion = models.CharField(max_length=100)

    class Meta:
        verbose_name = "Condición de IVA"
        verbose_name_plural = "Condiciones de IVA"

    def __str__(self):
        return f"{self.codigo} - {self.descripcion}"


class Perfil(models.Model):
    class Nombre(models.TextChoices):
        RESPONSABLE = "responsable", "Responsable"
        AYUDANTE = "ayudante", "Ayudante"
        ADMINISTRADOR = "administrador", "Administrador"

    nombre = models.CharField(max_length=20, choices=Nombre.choices, unique=True)

    class Meta:
        verbose_name = "Perfil"
        verbose_name_plural = "Perfiles"

    def __str__(self):
        return self.get_nombre_display()


class Usuario(models.Model):
    """Empleado del sistema: vincula el login (auth.User) con la sucursal en la
    que trabaja y el perfil que desempeña ahí. Cada sucursal debe tener al
    menos un usuario con perfil 'responsable' — esa regla de cardinalidad
    mínima no se puede expresar como constraint de base de datos, así que se
    valida desde la capa de aplicación (al dar de baja un usuario)."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="empleado"
    )
    sucursal = models.ForeignKey(Sucursal, on_delete=models.PROTECT, related_name="empleados")
    perfil = models.ForeignKey(Perfil, on_delete=models.PROTECT, related_name="usuarios")
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"
        ordering = ["sucursal", "perfil"]

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.perfil} - {self.sucursal})"
