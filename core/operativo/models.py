from django.db import models

from empresarial.models import Sucursal
from comercial.models import Proveedor


class TipoGanado(models.Model):
    nombre = models.CharField(max_length=50, unique=True)
    especie = models.CharField(max_length=50)
    descripcion = models.TextField(blank=True)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Tipo de ganado"
        verbose_name_plural = "Tipos de ganado"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class TipoProducto(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Tipo de producto"
        verbose_name_plural = "Tipos de producto"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Corte(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Corte"
        verbose_name_plural = "Cortes"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Composicion(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    tipo_ganado = models.ForeignKey(
        TipoGanado, on_delete=models.PROTECT, related_name="composiciones"
    )
    peso_promedio = models.DecimalField(max_digits=10, decimal_places=3)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Composición"
        verbose_name_plural = "Composiciones"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class ComposicionCorte(models.Model):
    composicion = models.ForeignKey(
        Composicion, on_delete=models.CASCADE, related_name="cortes"
    )
    corte = models.ForeignKey(Corte, on_delete=models.PROTECT, related_name="composiciones")
    porcentaje = models.DecimalField(max_digits=5, decimal_places=2)

    class Meta:
        verbose_name = "Composición Corte"
        verbose_name_plural = "Composiciones Cortes"
        unique_together = ("composicion", "corte")

    def __str__(self):
        return f"{self.composicion} - {self.corte} ({self.porcentaje}%)"

    @property
    def peso_estimado(self):
        return (self.composicion.peso_promedio * self.porcentaje) / 100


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
    class Estructura(models.TextChoices):
        SIMPLE = "simple", "Producto simple"
        COMPUESTO = "compuesto", "Producto compuesto"

    nombre = models.CharField(max_length=150)
    tipo_producto = models.ForeignKey(
        TipoProducto,
        on_delete=models.PROTECT,
        related_name="productos",
        null=True,
        blank=False
    )
    estructura = models.CharField(max_length=20, choices=Estructura.choices, default=Estructura.SIMPLE)
    imagen = models.ImageField(upload_to="productos/", null=True, blank=True)
    unidad_medida = models.CharField(max_length=10, default="kg")
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"
        ordering = ["nombre"]

    def __str__(self):
        return f"{self.nombre} (ID: {self.id})"


class ComponenteProducto(models.Model):
    producto_compuesto = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE,
        related_name="componentes",
        limit_choices_to={"estructura": Producto.Estructura.COMPUESTO}
    )
    producto_simple = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        related_name="usado_en",
        limit_choices_to={"estructura": Producto.Estructura.SIMPLE}
    )
    cantidad = models.DecimalField(max_digits=10, decimal_places=3)

    class Meta:
        verbose_name = "Componente de producto"
        verbose_name_plural = "Componentes de producto"
        unique_together = ("producto_compuesto", "producto_simple")

    def __str__(self):
        return f"{self.producto_compuesto} - {self.producto_simple} ({self.cantidad})"


class Lote(models.Model):
    codigo = models.CharField(max_length=30, unique=True)
    sucursal_origen = models.ForeignKey(
        Sucursal, on_delete=models.PROTECT, related_name="lotes_originados"
    )
    proveedor = models.ForeignKey(
        Proveedor,
        on_delete=models.PROTECT,
        related_name="lotes",
        null=True,
        blank=True,
    )
    fecha_ingreso = models.DateTimeField(auto_now_add=True)
    fecha_cierre = models.DateTimeField(null=True, blank=True)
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
    proveedor = models.ForeignKey(
        Proveedor,
        on_delete=models.PROTECT,
        related_name="piezas",
        null=True,
        blank=True,
    )
    referencia_proveedor = models.CharField(max_length=100, blank=True)
    estado = models.CharField(max_length=15, choices=Estado.choices, default=Estado.DISPONIBLE)
    peso = models.DecimalField(max_digits=10, decimal_places=3)
    fecha_alta = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Pieza"
        verbose_name_plural = "Piezas"
        ordering = ["-fecha_alta"]

    def __str__(self):
        return f"{self.codigo} ({self.producto})"


class Compra(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = "pendiente", "Pendiente"
        RECIBIDA = "recibida", "Recibida"
        RECHAZADA = "rechazada", "Rechazada"

    proveedor = models.ForeignKey(Proveedor, on_delete=models.PROTECT, related_name="compras")
    sucursal_destino = models.ForeignKey(
        Sucursal, on_delete=models.PROTECT, related_name="compras"
    )
    fecha_compra = models.DateField()
    referencia_proveedor = models.CharField(max_length=100, blank=True)
    observaciones = models.TextField(blank=True)
    estado = models.CharField(max_length=15, choices=Estado.choices, default=Estado.PENDIENTE)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Compra"
        verbose_name_plural = "Compras"
        ordering = ["-fecha_compra"]

    def __str__(self):
        return f"Compra {self.id} - {self.proveedor} ({self.fecha_compra})"

    def calcular_total(self):
        self.total = sum(item.subtotal for item in self.items.all())
        self.save()


class CompraItem(models.Model):
    compra = models.ForeignKey(Compra, on_delete=models.CASCADE, related_name="items")
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    cantidad = models.DecimalField(max_digits=10, decimal_places=3)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, editable=False)

    class Meta:
        verbose_name = "Item de compra"
        verbose_name_plural = "Items de compra"

    def __str__(self):
        return f"{self.producto} x {self.cantidad}"

    def save(self, *args, **kwargs):
        self.subtotal = self.cantidad * self.precio_unitario
        super().save(*args, **kwargs)
        self.compra.calcular_total()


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
    sucursal_destino = models.ForeignKey(
        Sucursal,
        on_delete=models.PROTECT,
        related_name="movimientos_destino",
        null=True,
        blank=True,
    )
    tipo = models.CharField(max_length=20, choices=Tipo.choices)
    peso = models.DecimalField(max_digits=10, decimal_places=3)
    fecha = models.DateTimeField(auto_now_add=True)
    referencia = models.CharField(max_length=100, blank=True)
    factura = models.ForeignKey(
        "administrativo.Factura",
        on_delete=models.PROTECT,
        related_name="movimientos_stock",
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name = "Movimiento de stock"
        verbose_name_plural = "Movimientos de stock"
        ordering = ["-fecha"]

    def __str__(self):
        return f"{self.tipo} {self.peso} {self.pieza} ({self.sucursal})"
