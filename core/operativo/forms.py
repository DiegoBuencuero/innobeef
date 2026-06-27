from django import forms

from .models import Lote, Producto


class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = ["sku", "nombre", "tipo", "unidad_medida", "activo"]
        widgets = {
            "sku": forms.TextInput(attrs={"class": "form-control"}),
            "nombre": forms.TextInput(attrs={"class": "form-control"}),
            "tipo": forms.Select(attrs={"class": "form-select"}),
            "unidad_medida": forms.TextInput(attrs={"class": "form-control"}),
            "activo": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class LoteForm(forms.ModelForm):
    class Meta:
        model = Lote
        fields = ["codigo", "sucursal_origen", "observaciones"]
        widgets = {
            "codigo": forms.TextInput(attrs={"class": "form-control"}),
            "sucursal_origen": forms.Select(attrs={"class": "form-select"}),
            "observaciones": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }
