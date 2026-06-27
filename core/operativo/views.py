from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView

from .forms import CategoriaProductoForm, LoteForm, ProductoForm
from .models import CategoriaProducto, Lote, MovimientoStock, Pieza, Producto


class CategoriaProductoListView(ListView):
    model = CategoriaProducto
    template_name = "operativo/categoria_list.html"
    context_object_name = "categorias"


class CategoriaProductoCreateView(CreateView):
    model = CategoriaProducto
    form_class = CategoriaProductoForm
    template_name = "operativo/categoria_form.html"
    success_url = reverse_lazy("operativo:categoria_list")


class ProductoListView(ListView):
    model = Producto
    template_name = "operativo/producto_list.html"
    context_object_name = "productos"


class ProductoCreateView(CreateView):
    model = Producto
    form_class = ProductoForm
    template_name = "operativo/producto_form.html"
    success_url = reverse_lazy("operativo:producto_list")


class LoteListView(ListView):
    model = Lote
    template_name = "operativo/lote_list.html"
    context_object_name = "lotes"


class LoteCreateView(CreateView):
    model = Lote
    form_class = LoteForm
    template_name = "operativo/lote_form.html"
    success_url = reverse_lazy("operativo:lote_list")


class PiezaListView(ListView):
    model = Pieza
    template_name = "operativo/pieza_list.html"
    context_object_name = "piezas"


class MovimientoStockListView(ListView):
    model = MovimientoStock
    template_name = "operativo/movimiento_list.html"
    context_object_name = "movimientos"
