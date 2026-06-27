from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView

from .forms import SucursalForm
from .models import Sucursal


class SucursalListView(ListView):
    model = Sucursal
    template_name = "empresarial/sucursal_list.html"
    context_object_name = "sucursales"


class SucursalCreateView(CreateView):
    model = Sucursal
    form_class = SucursalForm
    template_name = "empresarial/sucursal_form.html"
    success_url = reverse_lazy("empresarial:sucursal_list")
