from django.db import transaction
from django.shortcuts import redirect
from django.urls import reverse
from django.views.generic import CreateView, ListView, TemplateView

from .forms import (
    AplicacionCobranzaFormSet,
    AplicacionPagoFormSet,
    CobranzaForm,
    DetalleFacturaFormSet,
    FacturaForm,
    PagoForm,
)
from .models import Cobranza, Factura, Pago


class AdministrativoHomeView(TemplateView):
    template_name = "construccion.html"


class FacturaListView(ListView):
    model = Factura
    template_name = "administrativo/factura_list.html"
    context_object_name = "facturas"

    def get_queryset(self):
        return Factura.objects.filter(tipo_operacion=self.kwargs["tipo_operacion"])

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["tipo_operacion"] = self.kwargs["tipo_operacion"]
        return ctx


class FacturaCreateView(CreateView):
    model = Factura
    form_class = FacturaForm
    template_name = "administrativo/factura_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["tipo_operacion"] = self.kwargs["tipo_operacion"]
        return kwargs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["tipo_operacion"] = self.kwargs["tipo_operacion"]
        if "formset" not in kwargs:
            ctx["formset"] = DetalleFacturaFormSet(instance=self.object or Factura())
        return ctx

    @transaction.atomic
    def form_valid(self, form):
        form.instance.tipo_operacion = self.kwargs["tipo_operacion"]
        self.object = form.save(commit=False)
        formset = DetalleFacturaFormSet(self.request.POST, instance=self.object)
        if not formset.is_valid():
            return self.render_to_response(self.get_context_data(form=form, formset=formset))

        total = 0
        for detalle_form in formset.forms:
            if not detalle_form.cleaned_data or detalle_form.cleaned_data.get("DELETE"):
                continue
            cantidad = detalle_form.cleaned_data.get("cantidad") or 0
            precio_unitario = detalle_form.cleaned_data.get("precio_unitario") or 0
            total += cantidad * precio_unitario

        self.object.total = total
        self.object.save()

        detalles = formset.save(commit=False)
        for detalle in detalles:
            detalle.subtotal = detalle.cantidad * detalle.precio_unitario
            detalle.save()
        for obj in formset.deleted_objects:
            obj.delete()

        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse("administrativo:factura_list", kwargs={"tipo_operacion": self.kwargs["tipo_operacion"]})


class CobranzaListView(ListView):
    model = Cobranza
    template_name = "administrativo/cobranza_list.html"
    context_object_name = "cobranzas"


class CobranzaCreateView(CreateView):
    model = Cobranza
    form_class = CobranzaForm
    template_name = "administrativo/cobranza_form.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        if "formset" not in kwargs:
            ctx["formset"] = AplicacionCobranzaFormSet(instance=self.object or Cobranza())
        return ctx

    @transaction.atomic
    def form_valid(self, form):
        self.object = form.save()
        formset = AplicacionCobranzaFormSet(self.request.POST, instance=self.object)
        if not formset.is_valid():
            return self.render_to_response(self.get_context_data(form=form, formset=formset))
        formset.save()
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse("administrativo:cobranza_list")


class PagoListView(ListView):
    model = Pago
    template_name = "administrativo/pago_list.html"
    context_object_name = "pagos"


class PagoCreateView(CreateView):
    model = Pago
    form_class = PagoForm
    template_name = "administrativo/pago_form.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        if "formset" not in kwargs:
            ctx["formset"] = AplicacionPagoFormSet(instance=self.object or Pago())
        return ctx

    @transaction.atomic
    def form_valid(self, form):
        self.object = form.save()
        formset = AplicacionPagoFormSet(self.request.POST, instance=self.object)
        if not formset.is_valid():
            return self.render_to_response(self.get_context_data(form=form, formset=formset))
        formset.save()
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse("administrativo:pago_list")
