from django.db.models import Q, Sum
from django.http import JsonResponse
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, TemplateView, UpdateView

from comercial.models import Proveedor
from empresarial.models import Sucursal

from .forms import CategoriaProductoForm, CompraForm, CompraItemFormSet, LoteForm, ProductoForm
from .models import (
    CategoriaProducto,
    Composicion,
    Compra,
    Corte,
    Lote,
    MovimientoStock,
    Pieza,
    Producto,
    TipoGanado,
)


class CategoriaProductoListView(ListView):
    model = CategoriaProducto
    template_name = "operativo/categoria_list.html"
    context_object_name = "categorias"


class CategoriaProductoCreateView(CreateView):
    model = CategoriaProducto
    form_class = CategoriaProductoForm
    template_name = "operativo/categoria_form.html"
    success_url = reverse_lazy("operativo:categoria_list")


class CorteListView(ListView):
    model = Corte
    template_name = "operativo/corte_list.html"
    context_object_name = "cortes"


class CorteCreateView(CreateView):
    model = Corte
    fields = ["nombre", "descripcion", "activo"]
    template_name = "operativo/corte_form.html"
    success_url = reverse_lazy("operativo:corte_list")


class CorteUpdateView(UpdateView):
    model = Corte
    fields = ["nombre", "descripcion", "activo"]
    template_name = "operativo/corte_form.html"
    success_url = reverse_lazy("operativo:corte_list")


class CorteDeleteView(DeleteView):
    model = Corte
    template_name = "operativo/corte_confirm_delete.html"
    success_url = reverse_lazy("operativo:corte_list")


class ProductoListView(ListView):
    model = Producto
    template_name = "operativo/producto_list.html"
    context_object_name = "productos"


class ProductoCreateView(CreateView):
    model = Producto
    form_class = ProductoForm
    template_name = "operativo/producto_form.html"
    success_url = reverse_lazy("operativo:producto_list")


class ProductoUpdateView(UpdateView):
    model = Producto
    form_class = ProductoForm
    template_name = "operativo/producto_form.html"
    success_url = reverse_lazy("operativo:producto_list")


class ProductoDeleteView(DeleteView):
    model = Producto
    template_name = "operativo/producto_confirm_delete.html"
    success_url = reverse_lazy("operativo:producto_list")


class CompraListView(ListView):
    model = Compra
    template_name = "operativo/compra_list.html"
    context_object_name = "compras"
    paginate_by = 50

    def get_queryset(self):
        queryset = Compra.objects.prefetch_related('items__producto')

        # Filtros
        if self.request.GET.get('proveedor'):
            queryset = queryset.filter(proveedor_id=self.request.GET.get('proveedor'))

        if self.request.GET.get('sucursal'):
            queryset = queryset.filter(sucursal_destino_id=self.request.GET.get('sucursal'))

        if self.request.GET.get('estado'):
            queryset = queryset.filter(estado=self.request.GET.get('estado'))

        if self.request.GET.get('desde'):
            queryset = queryset.filter(fecha_compra__gte=self.request.GET.get('desde'))

        if self.request.GET.get('hasta'):
            queryset = queryset.filter(fecha_compra__lte=self.request.GET.get('hasta'))

        return queryset.order_by('-fecha_compra')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['proveedores'] = Proveedor.objects.filter(activo=True)
        context['sucursales'] = Sucursal.objects.filter(activa=True)
        return context


class CompraCreateView(CreateView):
    model = Compra
    form_class = CompraForm
    template_name = "operativo/compra_form.html"

    def get_context_data(self, **kwargs):
        data = super().get_context_data(**kwargs)

        # Si formset fue pasado en kwargs, usarlo directamente
        if "formset" in kwargs:
            data["formset"] = kwargs["formset"]
        else:
            # Si no, crear uno nuevo
            if self.request.POST and not self.request.POST.get('agregar_item'):
                data["formset"] = CompraItemFormSet(self.request.POST, instance=self.object, prefix='items')
            else:
                data["formset"] = CompraItemFormSet(instance=self.object, prefix='items')

        return data

    def post(self, request, *args, **kwargs):
        # Si se hizo click en "Agregar producto", recargar el formset con una fila extra
        if request.POST.get('agregar_item'):
            self.object = None
            # Copiar POST y aumentar TOTAL_FORMS
            post_data = request.POST.copy()
            total_forms = int(post_data.get('items-TOTAL_FORMS', 0))
            new_index = total_forms
            post_data['items-TOTAL_FORMS'] = str(total_forms + 1)

            # Agregar campos vacíos para la nueva fila
            post_data[f'items-{new_index}-producto'] = ''
            post_data[f'items-{new_index}-cantidad'] = ''
            post_data[f'items-{new_index}-precio_unitario'] = ''
            post_data[f'items-{new_index}-id'] = ''
            post_data[f'items-{new_index}-DELETE'] = ''

            # Crear formulario sin validación
            form = self.form_class(post_data, instance=self.object)
            formset = CompraItemFormSet(post_data, instance=self.object, prefix='items')

            # Renderizar manualmente para evitar validación
            context = self.get_context_data(form=form, formset=formset)
            return self.render_to_response(context)

        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        context = self.get_context_data()
        formset = context["formset"]
        if formset.is_valid():
            self.object = form.save()
            formset.instance = self.object
            formset.save()
            return super().form_valid(form)
        else:
            return self.form_invalid(form)

    def get_success_url(self):
        return reverse_lazy("operativo:compra_list")


class CompraUpdateView(UpdateView):
    model = Compra
    form_class = CompraForm
    template_name = "operativo/compra_form.html"

    def get_context_data(self, **kwargs):
        data = super().get_context_data(**kwargs)

        # Si formset fue pasado en kwargs, usarlo directamente
        if "formset" in kwargs:
            data["formset"] = kwargs["formset"]
        else:
            # Si no, crear uno nuevo
            if self.request.POST and not self.request.POST.get('agregar_item'):
                data["formset"] = CompraItemFormSet(self.request.POST, instance=self.object, prefix='items')
            else:
                data["formset"] = CompraItemFormSet(instance=self.object, prefix='items')

        return data

    def post(self, request, *args, **kwargs):
        # Si se hizo click en "Agregar producto", recargar el formset con una fila extra
        if request.POST.get('agregar_item'):
            self.object = self.get_object()
            post_data = request.POST.copy()
            total_forms = int(post_data.get('items-TOTAL_FORMS', 0))
            new_index = total_forms
            post_data['items-TOTAL_FORMS'] = str(total_forms + 1)

            # Agregar campos vacíos para la nueva fila
            post_data[f'items-{new_index}-producto'] = ''
            post_data[f'items-{new_index}-cantidad'] = ''
            post_data[f'items-{new_index}-precio_unitario'] = ''
            post_data[f'items-{new_index}-id'] = ''
            post_data[f'items-{new_index}-DELETE'] = ''

            form = self.form_class(post_data, instance=self.object)
            formset = CompraItemFormSet(post_data, instance=self.object, prefix='items')

            context = self.get_context_data(form=form, formset=formset)
            return self.render_to_response(context)

        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        context = self.get_context_data()
        formset = context["formset"]
        if formset.is_valid():
            self.object = form.save()
            formset.instance = self.object
            formset.save()
            return super().form_valid(form)
        else:
            return self.form_invalid(form)

    def get_success_url(self):
        return reverse_lazy("operativo:compra_list")


class CompraDeleteView(DeleteView):
    model = Compra
    template_name = "operativo/compra_confirm_delete.html"
    success_url = reverse_lazy("operativo:compra_list")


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


class ObtenerCategoriasView(TemplateView):
    def post(self, request, *args, **kwargs):
        tipo_producto = request.POST.get("tipo_producto")
        if not tipo_producto:
            return JsonResponse({"error": "Tipo de producto no especificado"}, status=400)

        tipo_map = {
            "carne vacuno": "Vacuno",
            "carne cerdo": "Cerdo",
            "carne pollo": "Pollo",
        }

        especie = tipo_map.get(tipo_producto.lower())
        if not especie:
            return JsonResponse({"categorias": []})

        categorias = TipoGanado.objects.filter(especie=especie, activo=True)
        categorias_data = [{"id": c.id, "nombre": c.nombre} for c in categorias]
        return JsonResponse({"categorias": categorias_data})


class ObtenerCortesView(TemplateView):
    def post(self, request, *args, **kwargs):
        tipo_ganado_id = request.POST.get("tipo_ganado_id")
        if not tipo_ganado_id:
            return JsonResponse({"error": "Tipo de ganado no especificado"}, status=400)

        try:
            tipo_ganado = TipoGanado.objects.get(id=tipo_ganado_id)
        except TipoGanado.DoesNotExist:
            return JsonResponse({"error": "Tipo de ganado no encontrado"}, status=404)

        especie_map = {
            "Vacuno": ["Cuadril", "Nalga", "Bola de lomo", "Lomo", "Tapa de nalga", "Tapa de bife", "Asado", "Pechito", "Matambre", "Vacío", "Entraña", "Costillar", "Falda", "Pecho", "Espinazo"],
            "Cerdo": ["Lomo (Cerdo)", "Costilla (Cerdo)", "Paleta (Cerdo)", "Jamón (Cerdo)", "Pecho (Cerdo)", "Tocino (Cerdo)", "Chuleta (Cerdo)"],
            "Pollo": ["Pechuga (Pollo)", "Muslo (Pollo)", "Ala (Pollo)", "Contramuslo (Pollo)"],
        }

        cortes_nombres = especie_map.get(tipo_ganado.especie, [])
        cortes = Corte.objects.filter(nombre__in=cortes_nombres, activo=True)
        cortes_data = [{"id": c.id, "nombre": c.nombre} for c in cortes]
        return JsonResponse({"cortes": cortes_data})


class ConfiguracionView(TemplateView):
    template_name = "operativo/configuracion.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["tipo_ganados"] = TipoGanado.objects.filter(activo=True)
        context["composiciones"] = Composicion.objects.filter(activo=True)
        return context

    def post(self, request, *args, **kwargs):
        composicion_id = request.POST.get("composicion_id")
        if not composicion_id:
            return JsonResponse({"error": "Composición no seleccionada"}, status=400)

        try:
            composicion = Composicion.objects.get(id=composicion_id)
        except Composicion.DoesNotExist:
            return JsonResponse({"error": "Composición no encontrada"}, status=404)

        cortes_data = []
        for comp_corte in composicion.cortes.all():
            cortes_data.append(
                {
                    "corte": comp_corte.corte.nombre,
                    "porcentaje": float(comp_corte.porcentaje),
                    "peso_estimado": float(comp_corte.peso_estimado),
                }
            )

        return JsonResponse(
            {"composicion": composicion.nombre, "peso_promedio": float(composicion.peso_promedio), "cortes": cortes_data}
        )
