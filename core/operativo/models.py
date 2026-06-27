from django.db import models

from empresarial.models import Sucursal


class CategoriaProducto(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.CharField(max_length=255, blank=True)

    class Meta:
        verbose_name = "Categoría de producto"
        verbose_name_plural = "Categorías de producto"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    class Tipo(models.TextChoices):
        UNIDAD_COMPUESTA = "unidad_compuesta", "Unidad compuesta (media res)"
        CORTE = "corte", "Corte individual"
        ELABORADO = "elaborado", "Producto elaborado"
        MERMA = "merma", "Merma"

    sku = models.CharField(max_length=30, unique=True)
    nombre = models.CharField(max_length=150)
    tipo = models.CharField(max_length=20, choices=Tipo.choices)
    categoria = models.ForeignKey(
        CategoriaProducto,
        on_delete=models.PROTECT,
        related_name="productos",
        null=True,
        blank=True,
    )
    unidad_medida = models.CharField(max_length=10, default="kg")
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"
        ordering = ["nombre"]

    def __str__(self):
        return f"{self.sku} - {self.nombre}"


class Lote(models.Model):
    codigo = models.CharField(max_length=30, unique=True)
    sucursal_origen = models.ForeignKey(
        Sucursal, on_delete=models.PROTECT, related_name="lotes_originados"
    )
    fecha_ingreso = models.DateTimeField(auto_now_add=True)
    observaciones = models.TextField(blank=True)

    class Meta:
        verbose_name = "Lote"
        verbose_name_plural = "Lotes"
        ordering = ["-fecha_ingreso"]

    def __str__(self):
        return self.codigo


class Pieza(models.Model):
    """Unidad física trazable: una media res, un corte individual o una pieza de
    elaborado. Es el eslabón entre el catálogo (Producto) y el historial de
    movimientos (MovimientoStock), y permite reconstruir el linaje completo de
    una pieza (de qué unidad compuesta derivó) para la trazabilidad end-to-end."""

    class Estado(models.TextChoices):
        DISPONIBLE = "disponible", "Disponible"
        EN_TRANSITO = "en_transito", "En tránsito"
        CONSUMIDA = "consumida", "Consumida"  # dada de baja por desposte, venta o merma

    codigo = models.CharField(max_length=40, unique=True)
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name="piezas")
    lote = models.ForeignKey(Lote, on_delete=models.PROTECT, related_name="piezas")
    pieza_origen = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="piezas_derivadas",
        help_text="Unidad compuesta de la que derivó este corte/subproducto (desposte).",
    )
    sucursal_actual = models.ForeignKey(Sucursal, on_delete=models.PROTECT, related_name="piezas")
    estado = models.CharField(max_length=15, choices=Estado.choices, default=Estado.DISPONIBLE)
    peso = models.DecimalField(max_digits=10, decimal_places=3)
    fecha_alta = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Pieza"
        verbose_name_plural = "Piezas"
        ordering = ["-fecha_alta"]

    def __str__(self):
        return f"{self.codigo} ({self.producto})"


class MovimientoStock(models.Model):
    class Tipo(models.TextChoices):
        INGRESO = "ingreso", "Ingreso"
        DESPOSTE_BAJA = "desposte_baja", "Baja por desposte"
        DESPOSTE_ALTA = "desposte_alta", "Alta por desposte"
        MERMA = "merma", "Merma"
        DESPACHO = "despacho", "Despacho a tránsito"
        RECEPCION = "recepcion", "Recepción confirmada"
        VENTA = "venta", "Venta"
        AJUSTE = "ajuste", "Ajuste"

    pieza = models.ForeignKey(Pieza, on_delete=models.PROTECT, related_name="movimientos")
    sucursal = models.ForeignKey(Sucursal, on_delete=models.PROTECT, related_name="movimientos")
    tipo = models.CharField(max_length=20, choices=Tipo.choices)
    peso = models.DecimalField(max_digits=10, decimal_places=3)
    fecha = models.DateTimeField(auto_now_add=True)
    referencia = models.CharField(max_length=100, blank=True)

    class Meta:
        verbose_name = "Movimiento de stock"
        verbose_name_plural = "Movimientos de stock"
        ordering = ["-fecha"]

    def __str__(self):
        return f"{self.tipo} {self.peso} {self.pieza} ({self.sucursal})"
