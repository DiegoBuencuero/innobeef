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
