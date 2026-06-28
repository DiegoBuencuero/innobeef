from django import forms
from django.forms import inlineformset_factory

from comercial.models import Proveedor
from empresarial.models import Sucursal

from .models import CategoriaProducto, Compra, CompraItem, Corte, Lote, Producto, TipoGanado


class CategoriaProductoForm(forms.ModelForm):
    class Meta:
        model = CategoriaProducto
        fields = ["nombre", "descripcion"]
        widgets = {
            "nombre": forms.TextInput(attrs={"class": "form-control"}),
            "descripcion": forms.TextInput(attrs={"class": "form-control"}),
        }


class ProductoForm(forms.ModelForm):
    tipo_ganado = forms.ModelChoiceField(
        queryset=TipoGanado.objects.filter(activo=True),
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
        label="Categoría de Producto"
    )
    corte = forms.ModelChoiceField(
        queryset=Corte.objects.filter(activo=True),
        required=False,
        widget=forms.Select(attrs={"class": "form-select"})
    )

    class Meta:
        model = Producto
        fields = ["nombre", "tipo_producto", "estructura", "imagen", "unidad_medida", "activo"]
        widgets = {
            "nombre": forms.TextInput(attrs={"class": "form-control"}),
            "tipo_producto": forms.Select(attrs={"class": "form-select", "id": "tipo-producto-select"}),
            "estructura": forms.Select(attrs={"class": "form-select"}),
            "imagen": forms.FileInput(attrs={"class": "form-control", "accept": "image/*"}),
            "unidad_medida": forms.TextInput(attrs={"class": "form-control"}),
            "activo": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Hacer que tipo_producto sea requerido
        self.fields['tipo_producto'].required = True


class CompraForm(forms.ModelForm):
    class Meta:
        model = Compra
        fields = ["proveedor", "sucursal_destino", "fecha_compra", "referencia_proveedor",
                  "observaciones", "estado"]
        widgets = {
            "proveedor": forms.Select(attrs={"class": "form-select"}),
            "sucursal_destino": forms.Select(attrs={"class": "form-select"}),
            "fecha_compra": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "referencia_proveedor": forms.TextInput(attrs={"class": "form-control"}),
            "observaciones": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "estado": forms.Select(attrs={"class": "form-select"}),
        }


class CompraItemForm(forms.ModelForm):
    class Meta:
        model = CompraItem
        fields = ["producto", "cantidad", "precio_unitario"]
        widgets = {
            "producto": forms.Select(attrs={"class": "form-select form-select-sm"}),
            "cantidad": forms.NumberInput(attrs={"class": "form-control form-control-sm", "step": "0.001"}),
            "precio_unitario": forms.NumberInput(attrs={"class": "form-control form-control-sm", "step": "0.01"}),
        }


CompraItemFormSet = inlineformset_factory(
    Compra,
    CompraItem,
    form=CompraItemForm,
    extra=5,
    can_delete=True
)


class LoteForm(forms.ModelForm):
    class Meta:
        model = Lote
        fields = ["codigo", "sucursal_origen", "observaciones"]
        widgets = {
            "codigo": forms.TextInput(attrs={"class": "form-control"}),
            "sucursal_origen": forms.Select(attrs={"class": "form-select"}),
            "observaciones": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }
