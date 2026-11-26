from django import forms

from . import models
from .validators import validar_rut

CLASE = "campo"


# ------------------------------------------------------- Widgets reutilizables

def texto(placeholder="", **extra):
    return forms.TextInput(attrs={"class": CLASE, "placeholder": placeholder, **extra})


def correo(placeholder="correo@ejemplo.cl"):
    return forms.EmailInput(attrs={"class": CLASE, "placeholder": placeholder})


def numero(placeholder="", **extra):
    return forms.NumberInput(attrs={"class": CLASE, "placeholder": placeholder, **extra})


def fecha():
    # type="date" muestra el selector de fecha del navegador; el formato ISO lo exige HTML5.
    return forms.DateInput(attrs={"class": CLASE, "type": "date"}, format="%Y-%m-%d")


def lista():
    return forms.Select(attrs={"class": CLASE})


def parrafo(filas=4, placeholder=""):
    return forms.Textarea(attrs={"class": CLASE, "rows": filas, "placeholder": placeholder})


def casilla():
    return forms.CheckboxInput(attrs={"class": "casilla"})


# ------------------------------------------------------------------ Catálogos

class RegionForm(forms.ModelForm):
    class Meta:
        model = models.Region
        fields = ["codigo", "nombre", "habilitado"]
        widgets = {
            "codigo": texto("Ej: 08", maxlength=2),
            "nombre": texto("Ej: Biobío"),
            "habilitado": casilla(),
        }


class ComunaForm(forms.ModelForm):
    class Meta:
        model = models.Comuna
        fields = ["codigo", "nombre", "region", "habilitado"]
        widgets = {
            "codigo": texto("Ej: 08101", maxlength=5),
            "nombre": texto("Ej: Concepción"),
            "region": lista(),
            "habilitado": casilla(),
        }


class TipoPropiedadForm(forms.ModelForm):
    class Meta:
        model = models.TipoPropiedad
        fields = ["nombre", "descripcion", "habilitado"]
        widgets = {
            "nombre": texto("Ej: Casa"),
            "descripcion": parrafo(3, "Breve descripción del tipo de propiedad"),
            "habilitado": casilla(),
        }


# ------------------------------------------------------------------- Personas

class RutMixin:
    """Valida el RUT con el mismo algoritmo que usa la API."""

    def clean_rut(self):
        return validar_rut(self.cleaned_data["rut"])


class PropietarioForm(RutMixin, forms.ModelForm):
    class Meta:
        model = models.Propietario
        fields = ["nombre", "apellido", "rut", "correo", "telefono", "habilitado"]
        widgets = {
            "nombre": texto("Nombre"),
            "apellido": texto("Apellido"),
            "rut": texto("12345678-5", maxlength=12),
            "correo": correo(),
            "telefono": texto("+56 9 1234 5678", type="tel"),
            "habilitado": casilla(),
        }


class ClienteForm(RutMixin, forms.ModelForm):
    class Meta:
        model = models.Cliente
        fields = ["nombre", "apellido", "rut", "correo", "telefono", "habilitado"]
        widgets = {
            "nombre": texto("Nombre"),
            "apellido": texto("Apellido"),
            "rut": texto("12345678-5", maxlength=12),
            "correo": correo(),
            "telefono": texto("+56 9 1234 5678", type="tel"),
            "habilitado": casilla(),
        }


class AgenteForm(RutMixin, forms.ModelForm):
    class Meta:
        model = models.Agente
        fields = ["nombre", "apellido", "rut", "correo", "telefono", "habilitado"]
        widgets = {
            "nombre": texto("Nombre"),
            "apellido": texto("Apellido"),
            "rut": texto("12345678-5", maxlength=12),
            "correo": correo(),
            "telefono": texto("+56 9 1234 5678", type="tel"),
            "habilitado": casilla(),
        }


# ---------------------------------------------------------------- Propiedades

class PropiedadForm(forms.ModelForm):
    class Meta:
        model = models.Propiedad
        fields = [
            "titulo", "descripcion", "tipo", "propietario", "comuna", "calle", "numero",
            "departamento", "superficie_m2", "dormitorios", "banios", "precio", "moneda",
            "estado", "habilitado",
        ]
        widgets = {
            "titulo": texto("Ej: Casa de tres dormitorios con patio"),
            "descripcion": parrafo(5, "Describe la propiedad: estado, orientación, cercanías..."),
            "tipo": lista(),
            "propietario": lista(),
            "comuna": lista(),
            "calle": texto("Nombre de la calle"),
            "numero": texto("Ej: 1234"),
            "departamento": texto("Ej: 502 (opcional)"),
            "superficie_m2": numero("Ej: 85.5", step="0.01", min="0"),
            "dormitorios": numero("0", min="0"),
            "banios": numero("0", min="0"),
            "precio": numero("Ej: 120000000", step="0.01", min="0"),
            "moneda": lista(),
            "estado": lista(),
            "habilitado": casilla(),
        }

    def clean_precio(self):
        precio = self.cleaned_data["precio"]
        if precio <= 0:
            raise forms.ValidationError("El precio debe ser mayor a cero.")
        return precio

    def clean_superficie_m2(self):
        superficie = self.cleaned_data["superficie_m2"]
        if superficie <= 0:
            raise forms.ValidationError("La superficie debe ser mayor a cero.")
        return superficie


# ------------------------------------------------------------------ Contratos

class ContratoForm(forms.ModelForm):
    class Meta:
        model = models.Contrato
        fields = [
            "tipo", "propiedad", "cliente", "agente", "fecha_inicio", "fecha_termino",
            "monto", "moneda", "estado", "observaciones", "habilitado",
        ]
        widgets = {
            "tipo": lista(),
            "propiedad": lista(),
            "cliente": lista(),
            "agente": lista(),
            "fecha_inicio": fecha(),
            "fecha_termino": fecha(),
            "monto": numero("Ej: 450000", step="0.01", min="0"),
            "moneda": lista(),
            "estado": lista(),
            "observaciones": parrafo(4, "Condiciones o notas del contrato"),
            "habilitado": casilla(),
        }

    def clean_monto(self):
        monto = self.cleaned_data["monto"]
        if monto <= 0:
            raise forms.ValidationError("El monto debe ser mayor a cero.")
        return monto

    def clean(self):
        datos = super().clean()
        inicio = datos.get("fecha_inicio")
        termino = datos.get("fecha_termino")
        if inicio and termino and termino < inicio:
            self.add_error("fecha_termino", "La fecha de término no puede ser anterior a la de inicio.")
        if datos.get("tipo") == models.Contrato.Tipo.ARRIENDO and not termino:
            self.add_error("fecha_termino", "Un contrato de arriendo requiere fecha de término.")
        return datos