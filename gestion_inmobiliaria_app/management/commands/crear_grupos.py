from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

APP = "gestion_inmobiliaria_app"

# Nombres de modelo tal como los usa Django en los permisos (view_<modelo>, etc.)
MODELOS = [
    "region",
    "comuna",
    "tipopropiedad",
    "propietario",
    "cliente",
    "agente",
    "propiedad",
    "contrato",
]

# Modelos donde el agente puede crear y editar.
MODELOS_AGENTE = ["propietario", "cliente", "propiedad", "contrato"]

# grupo -> {modelo: [acciones]}
GRUPOS = {
    "Administrador": {m: ["view", "add", "change", "delete"] for m in MODELOS},
    "Agente": {
        m: (["view", "add", "change"] if m in MODELOS_AGENTE else ["view"])
        for m in MODELOS
    },
    "Solo lectura": {m: ["view"] for m in MODELOS},
}


class Command(BaseCommand):
    help = "Crea los grupos Administrador, Agente y Solo lectura con sus permisos."

    def handle(self, *args, **options):
        for nombre, reglas in GRUPOS.items():
            codenames = [
                f"{accion}_{modelo}"
                for modelo, acciones in reglas.items()
                for accion in acciones
            ]
            permisos = Permission.objects.filter(
                content_type__app_label=APP, codename__in=codenames
            )
            if permisos.count() != len(codenames):
                self.stderr.write(
                    self.style.WARNING(
                        f"{nombre}: faltan permisos ({permisos.count()} de {len(codenames)}). "
                        "¿Aplicaste las migraciones (python manage.py migrate)?"
                    )
                )

            grupo, creado = Group.objects.get_or_create(name=nombre)
            grupo.permissions.set(permisos)
            estado = "creado" if creado else "actualizado"
            self.stdout.write(
                self.style.SUCCESS(f"Grupo '{nombre}' {estado} con {permisos.count()} permisos.")
            )