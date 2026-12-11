from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import ProtectedError
from django.shortcuts import redirect
from django.urls import reverse
from django.views.generic import (
    CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView,
)

from . import forms, models

# Entidades del panel de gestión: (clave para las URLs, nombre en plural, modelo)
ENTIDADES = [
    ("region", "Regiones", models.Region),
    ("comuna", "Comunas", models.Comuna),
    ("tipo_propiedad", "Tipos de propiedad", models.TipoPropiedad),
    ("propietario", "Propietarios", models.Propietario),
    ("cliente", "Clientes", models.Cliente),
    ("agente", "Agentes", models.Agente),
    ("propiedad", "Propiedades", models.Propiedad),
    ("contrato", "Contratos", models.Contrato),
]


def etiqueta(campo):
    """Nombre legible de un campo, con la primera letra en mayúscula."""
    texto = str(campo.verbose_name)
    return texto[:1].upper() + texto[1:]


def formatear(objeto, nombre):
    """Valor legible de un campo: opciones (choices), booleanos y vacíos."""
    campo = objeto._meta.get_field(nombre)
    if campo.choices:
        return getattr(objeto, f"get_{nombre}_display")()
    valor = getattr(objeto, nombre)
    if valor is None or valor == "":
        return "—"
    if isinstance(valor, bool):
        return "Sí" if valor else "No"
    return valor


def entidades_permitidas(usuario):
    """Entidades cuyo listado puede ver el usuario (permiso 'view_<modelo>')."""
    return [
        (clave, plural, modelo)
        for clave, plural, modelo in ENTIDADES
        if usuario.has_perm(f"{modelo._meta.app_label}.view_{modelo._meta.model_name}")
    ]


# ------------------------------------------------------------ Clases base

class ProtegidoMixin(LoginRequiredMixin, PermissionRequiredMixin):
    """Exige sesión iniciada y el permiso de Django que corresponde a la acción.

    - Sin sesión: redirige al login (settings.LOGIN_URL).
    - Con sesión pero sin el permiso: responde 403 (PermissionDenied).

    El permiso se arma como '<app>.<accion>_<modelo>', por ejemplo
    'gestion_inmobiliaria_app.change_propiedad'. Cada clase base define
    su 'accion': view, add, change o delete.
    """

    accion = "view"

    def get_permission_required(self):
        meta = self.model._meta
        return [f"{meta.app_label}.{self.accion}_{meta.model_name}"]


class CrudMixin:
    """Datos comunes a todas las pantallas: menú de navegación y nombres de la entidad."""

    clave = ""
    titulo = ""
    titulo_plural = ""

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto.update(
            clave=self.clave,
            titulo=self.titulo,
            titulo_plural=self.titulo_plural,
            url_lista=reverse(f"crud:{self.clave}_lista"),
            url_crear=reverse(f"crud:{self.clave}_crear"),
            menu=[
                (c, p, reverse(f"crud:{c}_lista"))
                for c, p, _ in entidades_permitidas(self.request.user)
            ],
        )
        return contexto


class PanelView(LoginRequiredMixin, TemplateView):
    """Panel de inicio: basta con tener sesión; solo muestra lo que el usuario puede ver."""

    template_name = "crud/panel.html"

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        permitidas = entidades_permitidas(self.request.user)
        contexto["menu"] = [(c, p, reverse(f"crud:{c}_lista")) for c, p, _ in permitidas]
        contexto["tarjetas"] = [
            (p, modelo.objects.count(), reverse(f"crud:{c}_lista")) for c, p, modelo in permitidas
        ]
        return contexto


class ListaBase(ProtegidoMixin, CrudMixin, ListView):
    accion = "view"
    template_name = "crud/lista.html"
    paginate_by = 10
    columnas = []

    def get_queryset(self):
        relaciones = [c for c in self.columnas if self.model._meta.get_field(c).is_relation]
        return super().get_queryset().select_related(*relaciones).order_by("pk")

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["encabezados"] = [etiqueta(self.model._meta.get_field(c)) for c in self.columnas]
        contexto["filas"] = [
            {
                "celdas": [formatear(o, c) for c in self.columnas],
                "url_detalle": reverse(f"crud:{self.clave}_detalle", args=[o.pk]),
                "url_editar": reverse(f"crud:{self.clave}_editar", args=[o.pk]),
                "url_eliminar": reverse(f"crud:{self.clave}_eliminar", args=[o.pk]),
            }
            for o in contexto["object_list"]
        ]
        return contexto


class DetalleBase(ProtegidoMixin, CrudMixin, DetailView):
    accion = "view"
    template_name = "crud/detalle.html"

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        objeto = self.object
        contexto["datos"] = [
            (etiqueta(c), formatear(objeto, c.name)) for c in objeto._meta.fields if c.name != "id"
        ]
        contexto["url_editar"] = reverse(f"crud:{self.clave}_editar", args=[objeto.pk])
        contexto["url_eliminar"] = reverse(f"crud:{self.clave}_eliminar", args=[objeto.pk])
        return contexto


class CrearBase(ProtegidoMixin, CrudMixin, SuccessMessageMixin, CreateView):
    accion = "add"
    template_name = "crud/formulario.html"
    success_message = "Registro creado correctamente."

    def get_success_url(self):
        return reverse(f"crud:{self.clave}_detalle", args=[self.object.pk])

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["accion"] = "Nuevo registro"
        contexto["url_cancelar"] = contexto["url_lista"]
        return contexto


class EditarBase(ProtegidoMixin, CrudMixin, SuccessMessageMixin, UpdateView):
    accion = "change"
    template_name = "crud/formulario.html"
    success_message = "Registro actualizado correctamente."

    def get_success_url(self):
        return reverse(f"crud:{self.clave}_detalle", args=[self.object.pk])

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["accion"] = "Editar registro"
        contexto["url_cancelar"] = reverse(f"crud:{self.clave}_detalle", args=[self.object.pk])
        return contexto


class EliminarBase(ProtegidoMixin, CrudMixin, DeleteView):
    accion = "delete"
    template_name = "crud/confirmar_eliminar.html"

    def get_success_url(self):
        return reverse(f"crud:{self.clave}_lista")

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["url_cancelar"] = reverse(f"crud:{self.clave}_detalle", args=[self.object.pk])
        return contexto

    def form_valid(self, form):
        # Las claves foráneas usan PROTECT: si hay registros asociados no se puede eliminar.
        try:
            respuesta = super().form_valid(form)
        except ProtectedError:
            messages.error(
                self.request, "No se puede eliminar: el registro tiene datos asociados."
            )
            return redirect(f"crud:{self.clave}_detalle", pk=self.object.pk)
        messages.success(self.request, "Registro eliminado correctamente.")
        return respuesta


# ------------------------------------------------------------ Regiones

class RegionConfig:
    model = models.Region
    clave = "region"
    titulo = "Región"
    titulo_plural = "Regiones"


class RegionLista(RegionConfig, ListaBase):
    columnas = ["codigo", "nombre", "habilitado"]


class RegionDetalle(RegionConfig, DetalleBase):
    pass


class RegionCrear(RegionConfig, CrearBase):
    form_class = forms.RegionForm


class RegionEditar(RegionConfig, EditarBase):
    form_class = forms.RegionForm


class RegionEliminar(RegionConfig, EliminarBase):
    pass


# ------------------------------------------------------------ Comunas

class ComunaConfig:
    model = models.Comuna
    clave = "comuna"
    titulo = "Comuna"
    titulo_plural = "Comunas"


class ComunaLista(ComunaConfig, ListaBase):
    columnas = ["codigo", "nombre", "region", "habilitado"]


class ComunaDetalle(ComunaConfig, DetalleBase):
    pass


class ComunaCrear(ComunaConfig, CrearBase):
    form_class = forms.ComunaForm


class ComunaEditar(ComunaConfig, EditarBase):
    form_class = forms.ComunaForm


class ComunaEliminar(ComunaConfig, EliminarBase):
    pass


# ------------------------------------------------------------ Tipos de propiedad

class TipoPropiedadConfig:
    model = models.TipoPropiedad
    clave = "tipo_propiedad"
    titulo = "Tipo de propiedad"
    titulo_plural = "Tipos de propiedad"


class TipoPropiedadLista(TipoPropiedadConfig, ListaBase):
    columnas = ["nombre", "descripcion", "habilitado"]


class TipoPropiedadDetalle(TipoPropiedadConfig, DetalleBase):
    pass


class TipoPropiedadCrear(TipoPropiedadConfig, CrearBase):
    form_class = forms.TipoPropiedadForm


class TipoPropiedadEditar(TipoPropiedadConfig, EditarBase):
    form_class = forms.TipoPropiedadForm


class TipoPropiedadEliminar(TipoPropiedadConfig, EliminarBase):
    pass


# ------------------------------------------------------------ Propietarios

class PropietarioConfig:
    model = models.Propietario
    clave = "propietario"
    titulo = "Propietario"
    titulo_plural = "Propietarios"


class PropietarioLista(PropietarioConfig, ListaBase):
    columnas = ["nombre", "apellido", "rut", "correo", "telefono"]


class PropietarioDetalle(PropietarioConfig, DetalleBase):
    pass


class PropietarioCrear(PropietarioConfig, CrearBase):
    form_class = forms.PropietarioForm


class PropietarioEditar(PropietarioConfig, EditarBase):
    form_class = forms.PropietarioForm


class PropietarioEliminar(PropietarioConfig, EliminarBase):
    pass


# ------------------------------------------------------------ Clientes

class ClienteConfig:
    model = models.Cliente
    clave = "cliente"
    titulo = "Cliente"
    titulo_plural = "Clientes"


class ClienteLista(ClienteConfig, ListaBase):
    columnas = ["nombre", "apellido", "rut", "correo", "telefono"]


class ClienteDetalle(ClienteConfig, DetalleBase):
    pass


class ClienteCrear(ClienteConfig, CrearBase):
    form_class = forms.ClienteForm


class ClienteEditar(ClienteConfig, EditarBase):
    form_class = forms.ClienteForm


class ClienteEliminar(ClienteConfig, EliminarBase):
    pass


# ------------------------------------------------------------ Agentes

class AgenteConfig:
    model = models.Agente
    clave = "agente"
    titulo = "Agente"
    titulo_plural = "Agentes"


class AgenteLista(AgenteConfig, ListaBase):
    columnas = ["nombre", "apellido", "rut", "correo", "telefono"]


class AgenteDetalle(AgenteConfig, DetalleBase):
    pass


class AgenteCrear(AgenteConfig, CrearBase):
    form_class = forms.AgenteForm


class AgenteEditar(AgenteConfig, EditarBase):
    form_class = forms.AgenteForm


class AgenteEliminar(AgenteConfig, EliminarBase):
    pass


# ------------------------------------------------------------ Propiedades

class PropiedadConfig:
    model = models.Propiedad
    clave = "propiedad"
    titulo = "Propiedad"
    titulo_plural = "Propiedades"


class PropiedadLista(PropiedadConfig, ListaBase):
    columnas = ["titulo", "tipo", "comuna", "superficie_m2", "precio", "estado"]


class PropiedadDetalle(PropiedadConfig, DetalleBase):
    pass


class PropiedadCrear(PropiedadConfig, CrearBase):
    form_class = forms.PropiedadForm


class PropiedadEditar(PropiedadConfig, EditarBase):
    form_class = forms.PropiedadForm


class PropiedadEliminar(PropiedadConfig, EliminarBase):
    pass


# ------------------------------------------------------------ Contratos

class ContratoConfig:
    model = models.Contrato
    clave = "contrato"
    titulo = "Contrato"
    titulo_plural = "Contratos"


class ContratoLista(ContratoConfig, ListaBase):
    columnas = ["tipo", "propiedad", "cliente", "agente", "fecha_inicio", "monto", "estado"]


class ContratoDetalle(ContratoConfig, DetalleBase):
    pass


class ContratoCrear(ContratoConfig, CrearBase):
    form_class = forms.ContratoForm


class ContratoEditar(ContratoConfig, EditarBase):
    form_class = forms.ContratoForm


class ContratoEliminar(ContratoConfig, EliminarBase):
    pass