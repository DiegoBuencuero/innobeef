from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

from comercial.models import Cliente, Proveedor
from empresarial.models import Sucursal
from operativo.models import Pieza, Producto


class CuentaCorriente(models.Model):
    """Cuenta corriente única por cliente, centralizada a nivel de toda la red
    (no por sucursal): un cobro o consumo en cualquier sucursal afecta el mismo
    saldo. Se crea automáticamente al crear el Cliente."""

    cliente = models.OneToOneField(Cliente, on_delete=models.CASCADE, related_name="cuenta_corriente")
    limite_credito = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    saldo = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    class Meta:
        verbose_name = "Cuenta corriente"
        verbose_name_plural = "Cuentas corrientes"

    def __str__(self):
        return f"Cuenta corriente de {self.cliente}"

    @property
    def disponible(self):
        return self.limite_credito - self.saldo


@receiver(post_save, sender=Cliente)
def crear_cuenta_corriente(sender, instance, created, **kwargs):
    if created:
        CuentaCorriente.objects.create(cliente=instance)


class TipoComprobante(models.Model):
    class Letra(models.TextChoices):
        A = "A", "A"
        B = "B", "B"
        C = "C", "C"

    class TipoOperacion(models.TextChoices):
        VENTA = "venta", "Venta"
        COMPRA = "compra", "Compra"

    codigo = models.CharField(max_length=10, unique=True)  # FA-A, FA-B, FA-C, NC-A...
    descripcion = models.CharField(max_length=100)
    letra = models.CharField(max_length=1, choices=Letra.choices)
    tipo_operacion = models.CharField(max_length=10, choices=TipoOperacion.choices)
    es_nota_credito = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Tipo de comprobante"
        verbose_name_plural = "Tipos de comprobante"

    def __str__(self):
        return f"{self.codigo} - {self.descripcion}"


class Factura(models.Model):
    """Comprobante único para compras y ventas (en vez de duplicar el modelo
    por operación): el tipo de tercero involucrado depende de tipo_operacion
    (cliente para venta, proveedor para compra)."""

    class TipoOperacion(models.TextChoices):
        VENTA = "venta", "Venta"
        COMPRA = "compra", "Compra"
        NOTA_CREDITO = "nota_credito", "Nota de crédito"

    tipo_operacion = models.CharField(max_length=15, choices=TipoOperacion.choices)
    tipo_comprobante = models.ForeignKey(TipoComprobante, on_delete=models.PROTECT, related_name="facturas")
    numero = models.CharField(max_length=20)
    fecha = models.DateField()
    sucursal = models.ForeignKey(Sucursal, on_delete=models.PROTECT, related_name="facturas")
    cliente = models.ForeignKey(
        Cliente, on_delete=models.PROTECT, null=True, blank=True, related_name="facturas"
    )
    proveedor = models.ForeignKey(
        Proveedor, on_delete=models.PROTECT, null=True, blank=True, related_name="facturas"
    )
    factura_original = models.ForeignKey(
        "self", on_delete=models.PROTECT, null=True, blank=True, related_name="notas_credito"
    )
    total = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        verbose_name = "Factura"
        verbose_name_plural = "Facturas"
        ordering = ["-fecha"]
        constraints = [
            models.UniqueConstraint(
                fields=["tipo_comprobante", "numero"], name="factura_unica_por_comprobante"
            )
        ]

    def __str__(self):
        return f"{self.tipo_comprobante.codigo} {self.numero}"

    @property
    def monto_aplicado(self):
        if self.tipo_operacion == self.TipoOperacion.COMPRA:
            total = self.aplicaciones_pago.aggregate(total=models.Sum("monto_aplicado"))["total"]
        else:
            total = self.aplicaciones_cobranza.aggregate(total=models.Sum("monto_aplicado"))["total"]
        return total or 0

    @property
    def saldo_pendiente(self):
        return self.total - self.monto_aplicado


class DetalleFactura(models.Model):
    """Línea de factura. Cuando la operación afecta stock, referencia la
    Pieza concreta despachada/recibida (no solo el Producto genérico), para
    no perder la trazabilidad pieza-a-pieza al facturar."""

    factura = models.ForeignKey(Factura, on_delete=models.CASCADE, related_name="detalles")
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name="detalles_factura")
    pieza = models.ForeignKey(
        Pieza, on_delete=models.PROTECT, null=True, blank=True, related_name="detalles_factura"
    )
    cantidad = models.DecimalField(max_digits=10, decimal_places=3)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        verbose_name = "Detalle de factura"
        verbose_name_plural = "Detalles de factura"

    def __str__(self):
        return f"{self.producto} x {self.cantidad}"


class Cobranza(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT, related_name="cobranzas")
    fecha = models.DateField()
    monto_total = models.DecimalField(max_digits=12, decimal_places=2)
    medio_cobro = models.CharField(max_length=30, blank=True)
    referencia = models.CharField(max_length=100, blank=True)

    class Meta:
        verbose_name = "Cobranza"
        verbose_name_plural = "Cobranzas"
        ordering = ["-fecha"]

    def __str__(self):
        return f"Cobranza {self.monto_total} - {self.cliente}"

    @property
    def monto_aplicado(self):
        return self.aplicaciones.aggregate(total=models.Sum("monto_aplicado"))["total"] or 0

    @property
    def saldo_sin_aplicar(self):
        return self.monto_total - self.monto_aplicado


class AplicacionCobranza(models.Model):
    cobranza = models.ForeignKey(Cobranza, on_delete=models.CASCADE, related_name="aplicaciones")
    factura = models.ForeignKey(
        Factura,
        on_delete=models.PROTECT,
        related_name="aplicaciones_cobranza",
        limit_choices_to={"tipo_operacion": Factura.TipoOperacion.VENTA},
    )
    monto_aplicado = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        verbose_name = "Aplicación de cobranza"
        verbose_name_plural = "Aplicaciones de cobranza"

    def __str__(self):
        return f"${self.monto_aplicado} a {self.factura}"


@receiver(post_save, sender=Factura)
def debitar_cuenta_corriente_por_factura(sender, instance, created, **kwargs):
    """Una factura de venta incrementa la deuda del cliente en su cuenta
    corriente apenas se emite (no espera a que se cobre)."""
    if created and instance.tipo_operacion == Factura.TipoOperacion.VENTA and instance.cliente_id:
        cuenta = instance.cliente.cuenta_corriente
        cuenta.saldo = models.F("saldo") + instance.total
        cuenta.save(update_fields=["saldo"])


@receiver(post_save, sender=AplicacionCobranza)
def acreditar_cuenta_corriente_por_cobranza(sender, instance, created, **kwargs):
    """Cada aplicación de una cobranza a una factura reduce la deuda del
    cliente, sin importar en qué sucursal se haya cobrado."""
    if created:
        cuenta = instance.cobranza.cliente.cuenta_corriente
        cuenta.saldo = models.F("saldo") - instance.monto_aplicado
        cuenta.save(update_fields=["saldo"])


class Pago(models.Model):
    proveedor = models.ForeignKey(Proveedor, on_delete=models.PROTECT, related_name="pagos")
    fecha = models.DateField()
    monto_total = models.DecimalField(max_digits=12, decimal_places=2)
    medio_pago = models.CharField(max_length=30, blank=True)
    referencia = models.CharField(max_length=100, blank=True)

    class Meta:
        verbose_name = "Pago"
        verbose_name_plural = "Pagos"
        ordering = ["-fecha"]

    def __str__(self):
        return f"Pago {self.monto_total} - {self.proveedor}"

    @property
    def monto_aplicado(self):
        return self.aplicaciones.aggregate(total=models.Sum("monto_aplicado"))["total"] or 0

    @property
    def saldo_sin_aplicar(self):
        return self.monto_total - self.monto_aplicado


class AplicacionPago(models.Model):
    pago = models.ForeignKey(Pago, on_delete=models.CASCADE, related_name="aplicaciones")
    factura = models.ForeignKey(
        Factura,
        on_delete=models.PROTECT,
        related_name="aplicaciones_pago",
        limit_choices_to={"tipo_operacion": Factura.TipoOperacion.COMPRA},
    )
    monto_aplicado = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        verbose_name = "Aplicación de pago"
        verbose_name_plural = "Aplicaciones de pago"

    def __str__(self):
        return f"${self.monto_aplicado} a {self.factura}"
