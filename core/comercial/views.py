from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView, TemplateView

from .forms import ClienteForm, ProveedorForm
from .models import Cliente, Proveedor


class ComercialHomeView(TemplateView):
    template_name = "construccion.html"


class ClienteListView(ListView):
    model = Cliente
    template_name = "comercial/cliente_list.html"
    context_object_name = "clientes"


class ClienteCreateView(CreateView):
    model = Cliente
    form_class = ClienteForm
    template_name = "comercial/cliente_form.html"
    success_url = reverse_lazy("comercial:cliente_list")


class ProveedorListView(ListView):
    model = Proveedor
    template_name = "comercial/proveedor_list.html"
    context_object_name = "proveedores"


class ProveedorCreateView(CreateView):
    model = Proveedor
    form_class = ProveedorForm
    template_name = "comercial/proveedor_form.html"
    success_url = reverse_lazy("comercial:proveedor_list")
