from django.urls import path

from . import views_crud as v

app_name = "crud"

# (clave, ruta, lista, detalle, crear, editar, eliminar)
ENTIDADES = [
    ("region", "regiones", v.RegionLista, v.RegionDetalle, v.RegionCrear, v.RegionEditar, v.RegionEliminar),
    ("comuna", "comunas", v.ComunaLista, v.ComunaDetalle, v.ComunaCrear, v.ComunaEditar, v.ComunaEliminar),
    ("tipo_propiedad", "tipos-propiedad", v.TipoPropiedadLista, v.TipoPropiedadDetalle, v.TipoPropiedadCrear, v.TipoPropiedadEditar, v.TipoPropiedadEliminar),
    ("propietario", "propietarios", v.PropietarioLista, v.PropietarioDetalle, v.PropietarioCrear, v.PropietarioEditar, v.PropietarioEliminar),
    ("cliente", "clientes", v.ClienteLista, v.ClienteDetalle, v.ClienteCrear, v.ClienteEditar, v.ClienteEliminar),
    ("agente", "agentes", v.AgenteLista, v.AgenteDetalle, v.AgenteCrear, v.AgenteEditar, v.AgenteEliminar),
    ("propiedad", "propiedades", v.PropiedadLista, v.PropiedadDetalle, v.PropiedadCrear, v.PropiedadEditar, v.PropiedadEliminar),
    ("contrato", "contratos", v.ContratoLista, v.ContratoDetalle, v.ContratoCrear, v.ContratoEditar, v.ContratoEliminar),
]

urlpatterns = [
    path("", v.PanelView.as_view(), name="panel"),
]

for clave, ruta, lista, detalle, crear, editar, eliminar in ENTIDADES:
    urlpatterns += [
        path(f"{ruta}/", lista.as_view(), name=f"{clave}_lista"),
        path(f"{ruta}/nuevo/", crear.as_view(), name=f"{clave}_crear"),
        path(f"{ruta}/<int:pk>/", detalle.as_view(), name=f"{clave}_detalle"),
        path(f"{ruta}/<int:pk>/editar/", editar.as_view(), name=f"{clave}_editar"),
        path(f"{ruta}/<int:pk>/eliminar/", eliminar.as_view(), name=f"{clave}_eliminar"),
    ]