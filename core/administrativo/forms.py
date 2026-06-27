from django import forms

from .models import (
    AplicacionCobranza,
    AplicacionPago,
    Cobranza,
    DetalleFactura,
    Factura,
    Pago,
    TipoComprobante,
)


class FacturaForm(forms.ModelForm):
    class Meta:
        model = Factura
        fields = ["tipo_comprobante", "numero", "fecha", "sucursal", "cliente", "proveedor"]
        widgets = {
            "tipo_comprobante": forms.Select(attrs={"class": "form-select"}),
            "numero": forms.TextInput(attrs={"class": "form-control"}),
            "fecha": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "sucursal": forms.Select(attrs={"class": "form-select"}),
            "cliente": forms.Select(attrs={"class": "form-select"}),
            "proveedor": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, tipo_operacion=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.tipo_operacion = tipo_operacion
        if tipo_operacion == Factura.TipoOperacion.VENTA:
            self.fields["tipo_comprobante"].queryset = TipoComprobante.objects.filter(
                tipo_operacion=TipoComprobante.TipoOperacion.VENTA, es_nota_credito=False
            )
            del self.fields["proveedor"]
        elif tipo_operacion == Factura.TipoOperacion.COMPRA:
            self.fields["tipo_comprobante"].queryset = TipoComprobante.objects.filter(
                tipo_operacion=TipoComprobante.TipoOperacion.COMPRA
            )
            del self.fields["cliente"]


DetalleFacturaFormSet = forms.inlineformset_factory(
    Factura,
    DetalleFactura,
    fields=["producto", "pieza", "cantidad", "precio_unitario"],
    extra=3,
    can_delete=True,
    widgets={
        "producto": forms.Select(attrs={"class": "form-select"}),
        "pieza": forms.Select(attrs={"class": "form-select"}),
        "cantidad": forms.NumberInput(attrs={"class": "form-control", "step": "0.001"}),
        "precio_unitario": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
    },
)


class CobranzaForm(forms.ModelForm):
    class Meta:
        model = Cobranza
        fields = ["cliente", "fecha", "monto_total", "medio_cobro", "referencia"]
        widgets = {
            "cliente": forms.Select(attrs={"class": "form-select"}),
            "fecha": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "monto_total": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "medio_cobro": forms.TextInput(attrs={"class": "form-control"}),
            "referencia": forms.TextInput(attrs={"class": "form-control"}),
        }


AplicacionCobranzaFormSet = forms.inlineformset_factory(
    Cobranza,
    AplicacionCobranza,
    fields=["factura", "monto_aplicado"],
    extra=3,
    can_delete=True,
    widgets={
        "factura": forms.Select(attrs={"class": "form-select"}),
        "monto_aplicado": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
    },
)


class PagoForm(forms.ModelForm):
    class Meta:
        model = Pago
        fields = ["proveedor", "fecha", "monto_total", "medio_pago", "referencia"]
        widgets = {
            "proveedor": forms.Select(attrs={"class": "form-select"}),
            "fecha": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "monto_total": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "medio_pago": forms.TextInput(attrs={"class": "form-control"}),
            "referencia": forms.TextInput(attrs={"class": "form-control"}),
        }


AplicacionPagoFormSet = forms.inlineformset_factory(
    Pago,
    AplicacionPago,
    fields=["factura", "monto_aplicado"],
    extra=3,
    can_delete=True,
    widgets={
        "factura": forms.Select(attrs={"class": "form-select"}),
        "monto_aplicado": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
    },
)
