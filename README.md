# Gestión Inmobiliaria - API REST con Django REST Framework

API REST para administrar una inmobiliaria: propiedades, propietarios, clientes, agentes y contratos de arriendo o venta. Cada recurso ofrece **CRUD completo** (GET, POST, PUT, PATCH y DELETE).

Proyecto de la **Evaluación N.° 2 - Programación Backend** (modalidad individual).

| | |
|---|---|
| **Estudiante** | Erik Jara |
| **Docente** | Erick Bailey Rebolledo |
| **Sistema operativo de desarrollo** | EndeavourOS (Linux, basado en Arch) |
| **Base de datos** | MariaDB |

---

## 1. Tecnologías

| Tecnología | Uso |
|---|---|
| Python 3.12+ | Lenguaje |
| Django | Framework web |
| Django REST Framework | Serializadores, ViewSets y Router |
| MariaDB + mysqlclient | Base de datos y driver de conexión |
| python-decouple | Lectura de variables de entorno desde `.env` |

---

## 2. Estructura del proyecto

```
.
├── manage.py
├── requirements.txt
├── sql.sql                        # Script SQL: base de datos, usuario y permisos
├── .env                           # Variables de entorno (SECRET_KEY y conexión)
├── README.md
├── motor_django/                  # Configuración del proyecto
│   ├── settings.py
│   └── urls.py                    # Sitio público, panel de gestión, admin e include de la API
└── gestion_inmobiliaria_app/      # Aplicación principal
    ├── models.py                  # Modelo de datos (8 modelos)
    ├── serializers.py             # Serializadores y validaciones
    ├── views.py                   # ModelViewSet por recurso (API REST)
    ├── views_web.py               # Vistas del sitio público (inicio, catálogo, detalle)
    ├── views_crud.py              # CRUD web con vistas basadas en clases (CBV)
    ├── forms.py                   # ModelForm con widgets personalizados
    ├── validators.py              # Validador de RUT compartido por formularios y API
    ├── urls.py                    # Rutas de la API mediante DefaultRouter
    ├── urls_crud.py               # Rutas del CRUD web (namespace «crud»)
    ├── admin.py
    ├── templates/                 # Sitio público (base, inicio, catalogo, detalle, ficha, 404)
    │   └── crud/                  # Panel de gestión (base_crud, panel, lista, detalle, formulario, confirmar_eliminar)
    ├── fixtures/                  # Datos iniciales en JSON (regiones y tipos de propiedad)
    └── migrations/                # Migraciones de la base de datos
```

---

## 3. Requisitos previos (EndeavourOS / Arch Linux)

```bash
sudo pacman -Syu
sudo pacman -S python python-pip git base-devel pkgconf mariadb mariadb-libs
```

`mariadb-libs`, `base-devel` y `pkgconf` son necesarios para compilar `mysqlclient`.

---

## 4. Instalación

```bash
git clone https://github.com/Nsub272/gestion_inmobiliaria_api.git
cd gestion_inmobiliaria_api

python -m venv venv
source venv/bin/activate          # en fish: source venv/bin/activate.fish
python -m pip install --upgrade pip
pip install -r requirements.txt
```


---

## 5. Configuración de MariaDB

Inicializar el servidor (solo la primera vez) y levantar el servicio:

```bash
sudo mariadb-install-db --user=mysql --basedir=/usr --datadir=/var/lib/mysql
sudo systemctl enable --now mariadb
```

Ejecutar el script que crea la base de datos, el usuario y asigna los permisos:

```bash
sudo mariadb < sql.sql
```

El script `sql.sql` contiene:

```sql
CREATE DATABASE IF NOT EXISTS gestion_inmobiliaria_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'inmo_user'@'localhost' IDENTIFIED BY '<contraseña del archivo sql.sql>';

GRANT ALL PRIVILEGES ON gestion_inmobiliaria_db.* TO 'inmo_user'@'localhost';

GRANT ALL PRIVILEGES ON `test\_gestion\_inmobiliaria\_db`.* TO 'inmo_user'@'localhost';

FLUSH PRIVILEGES;
```

Comprobar que el usuario funciona:

```bash
mariadb -u inmo_user -p -e "SHOW DATABASES;"
```

Debe aparecer `gestion_inmobiliaria_db`.

---

## 6. Variables de entorno

Las credenciales y la `SECRET_KEY` **no están escritas en `settings.py`**: se leen desde el archivo `.env`, ubicado junto a `manage.py`.

```env
SECRET_KEY='clave_secreta_de_django'
DEBUG=False

DB_NAME=gestion_inmobiliaria_db
DB_USER=inmo_user
DB_PASSWORD=<misma contraseña de sql.sql>
DB_HOST=localhost
DB_PORT=3306
```

| Variable | Descripción |
|---|---|
| `SECRET_KEY` | Clave secreta de Django |
| `DEBUG` | `False` por defecto: oculta datos internos y muestra las páginas de error propias. `True` solo para depurar |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD` | Datos de conexión creados con `sql.sql` |
| `DB_HOST`, `DB_PORT` | Servidor y puerto de MariaDB |

Las credenciales de este repositorio son solo de desarrollo. Para generar una `SECRET_KEY` nueva:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

---

## 7. Migraciones y ejecución

```bash
python manage.py migrate
python manage.py loaddata regiones tipos_propiedad    # datos iniciales
python manage.py createsuperuser    # opcional, para el panel /admin/
python manage.py runserver --insecure
```

`--insecure` permite que `runserver` sirva los archivos estáticos (panel `/admin/` e interfaz navegable de la API) cuando `DEBUG=False`. Es solo para uso local.

El comando `loaddata` carga desde `gestion_inmobiliaria_app/fixtures/` las 16 regiones de Chile y 5 tipos de propiedad. Es seguro ejecutarlo más de una vez: no duplica registros.

Las migraciones del modelo ya están incluidas en `gestion_inmobiliaria_app/migrations/`. Si se modifica `models.py`:

```bash
python manage.py makemigrations
python manage.py migrate
```

| Sección | URL |
|---|---|
| Sitio público (bienvenida) | `http://127.0.0.1:8000/` |
| Panel de gestión (CRUD web) | `http://127.0.0.1:8000/gestion/` |
| API (raíz del router) | `http://127.0.0.1:8000/gestion_inmobiliaria_app/` |
| Panel de administración | `http://127.0.0.1:8000/admin/` |

---

## 8. Sitio público y manejo de errores

El núcleo del proyecto es la API REST: todas las operaciones CRUD están disponibles mediante los endpoints generados por los `ModelViewSet`. Como complemento, se incluye un sitio web de solo lectura que **no expone datos internos del backend**:

| Página | Ruta | Contenido |
|---|---|---|
| Inicio | `/` | Portada con buscador, propiedades recién publicadas, servicios y contacto |
| Catálogo | `/propiedades/` | Listado con filtros (tipo, comuna, dormitorios) y paginación |
| Detalle | `/propiedades/<id>/` | Características, precio y botón de consulta |

- Solo se muestran propiedades **habilitadas y en estado `DISPONIBLE`**.
- Del inmueble se publica únicamente la comuna y la región: nunca la dirección exacta ni los datos del propietario.
- Los precios se muestran en formato chileno (`$120.000.000` o `UF 3.500,50`).
- Las plantillas están en `gestion_inmobiliaria_app/templates/` y extienden `base.html`.

### Errores

| Código | Situación |
|---|---|
| `400` | Datos inválidos o duplicados en la API (RUT incorrecto, precio negativo, fechas incoherentes) |
| `404` | Recurso inexistente: la API responde en JSON y el sitio muestra la página personalizada `404.html` |
| `409` | No se puede eliminar un registro con datos asociados (`PROTECT`) |

El proyecto se entrega con `DEBUG=False`, de modo que ninguna página de error muestra rutas ni información interna del servidor. Con `DEBUG=True` Django mostraría su pantalla técnica de depuración.

---

## 9. CRUD web con vistas basadas en clases (Evaluación 3)

Complementa a la API REST con un panel de gestión construido con las herramientas nativas de Django. **Las 8 entidades** del modelo tienen sus 5 vistas, sin omisiones ni justificaciones pendientes:

| Entidad | Listado | Detalle | Crear | Editar | Eliminar |
|---|---|---|---|---|---|
| Regiones | `/gestion/regiones/` | `/gestion/regiones/<id>/` | `/gestion/regiones/nuevo/` | `/gestion/regiones/<id>/editar/` | `/gestion/regiones/<id>/eliminar/` |
| Comunas | `/gestion/comunas/` | ... | ... | ... | ... |
| Tipos de propiedad | `/gestion/tipos-propiedad/` | ... | ... | ... | ... |
| Propietarios | `/gestion/propietarios/` | ... | ... | ... | ... |
| Clientes | `/gestion/clientes/` | ... | ... | ... | ... |
| Agentes | `/gestion/agentes/` | ... | ... | ... | ... |
| Propiedades | `/gestion/propiedades/` | ... | ... | ... | ... |
| Contratos | `/gestion/contratos/` | ... | ... | ... | ... |

Todas siguen el mismo patrón de rutas. El punto de entrada es `/gestion/`, que muestra un panel con el total de registros de cada entidad.

**Cómo está organizado**

- **`views_crud.py`**: cinco clases base (`ListaBase`, `DetalleBase`, `CrearBase`, `EditarBase`, `EliminarBase`) que heredan de `ListView`, `DetailView`, `CreateView`, `UpdateView` y `DeleteView`. Cada entidad define sus cinco clases indicando solo el modelo, el formulario y las columnas del listado.
- **`forms.py`**: un `ModelForm` por entidad, con los campos expuestos de forma explícita y widgets personalizados: `TextInput`, `NumberInput`, `EmailInput`, `DateInput`, `Select`, `Textarea` y `CheckboxInput`, con atributos HTML como `class`, `placeholder`, `rows`, `min` y `step`. Los formularios no se definen en `views.py`.
- **`urls_crud.py`**: registra las 40 rutas con el namespace `crud` (por ejemplo `crud:region_lista`).
- **Plantillas** (`templates/crud/`): `lista.html`, `detalle.html`, `formulario.html` y `confirmar_eliminar.html` se reutilizan para todas las entidades.

**Comportamiento**

- La eliminación siempre pide **confirmación previa**.
- Si un registro tiene datos asociados (por ejemplo una región con comunas), no se elimina y se muestra un mensaje de error.
- Los formularios validan el RUT (módulo 11), los montos y precios positivos y la coherencia de fechas en contratos. El validador del RUT está en `validators.py` y lo usan tanto los formularios como la API.
- El menú lateral y los botones permiten navegar entre todas las pantallas. Desde el sitio público se accede al panel con el enlace «Panel de gestión».
- La **vista pública de bienvenida** es la página de inicio (`/`).

> **Nota de seguridad:** el panel no exige autenticación, porque la evaluación no lo solicita. En un sitio real habría que protegerlo con inicio de sesión y permisos.

---

## 10. Arquitectura de la API

| Componente | Archivo | Función |
|---|---|---|
| Modelos | `models.py` | Clases que el ORM mapea a tablas de MariaDB |
| Serializadores | `serializers.py` | `ModelSerializer`: convierten modelos a JSON y validan los datos |
| ViewSets | `views.py` | `ModelViewSet`: implementan el CRUD completo de cada modelo |
| Rutas | `urls.py` | `DefaultRouter`: genera los endpoints de cada ViewSet |
| Formularios | `forms.py` | `ModelForm` con campos explícitos y widgets personalizados |
| Vistas CBV | `views_crud.py` | `ListView`, `DetailView`, `CreateView`, `UpdateView` y `DeleteView` de cada entidad |
| Rutas del CRUD web | `urls_crud.py` | Registra las 40 rutas del panel de gestión |
| Rutas raíz | `motor_django/urls.py` | Sitio público, panel, admin e `include()` de la API |

---

## 11. Modelo de datos

```
Region 1 ── N Comuna 1 ── N Propiedad N ── 1 TipoPropiedad
                               │        N ── 1 Propietario
                               1
                               N
Cliente 1 ── N Contrato N ── 1 Agente
```

| Modelo | Descripción |
|---|---|
| `Region`, `Comuna`, `TipoPropiedad` | Catálogos de ubicación y tipos de propiedad |
| `Propietario`, `Cliente`, `Agente` | Personas (nombre, apellido, RUT único, correo, teléfono) |
| `Propiedad` | Inmueble con dirección, superficie, dormitorios, baños, precio, moneda (CLP/UF) y estado |
| `Contrato` | Arriendo o venta que une una propiedad, un cliente y un agente |

Todos los modelos incluyen `habilitado`, `created_at` y `updated_at`. Las claves foráneas usan `on_delete=PROTECT`.

---

## 12. Endpoints

Todos los recursos cuelgan de `/gestion_inmobiliaria_app/`:

| Recurso | Ruta base |
|---|---|
| Regiones | `/gestion_inmobiliaria_app/regiones/` |
| Comunas | `/gestion_inmobiliaria_app/comunas/` |
| Tipos de propiedad | `/gestion_inmobiliaria_app/tipos-propiedad/` |
| Propietarios | `/gestion_inmobiliaria_app/propietarios/` |
| Clientes | `/gestion_inmobiliaria_app/clientes/` |
| Agentes | `/gestion_inmobiliaria_app/agentes/` |
| Propiedades | `/gestion_inmobiliaria_app/propiedades/` |
| Contratos | `/gestion_inmobiliaria_app/contratos/` |

Cada recurso admite:

| Método | Ruta | Acción |
|---|---|---|
| `GET` | `<ruta base>/` | Listar |
| `POST` | `<ruta base>/` | Crear |
| `GET` | `<ruta base>/{id}/` | Obtener uno |
| `PUT` | `<ruta base>/{id}/` | Actualizar completo |
| `PATCH` | `<ruta base>/{id}/` | Actualizar parcialmente |
| `DELETE` | `<ruta base>/{id}/` | Eliminar |

Además, todas las listas aceptan `?search=texto` y `?ordering=campo`.

### Ejemplos con curl

```bash
curl -X POST http://127.0.0.1:8000/gestion_inmobiliaria_app/regiones/ \
  -H "Content-Type: application/json" \
  -d '{"codigo": "08", "nombre": "Biobío"}'

curl -X PATCH http://127.0.0.1:8000/gestion_inmobiliaria_app/regiones/1/ \
  -H "Content-Type: application/json" \
  -d '{"nombre": "Región del Biobío"}'

curl -X DELETE http://127.0.0.1:8000/gestion_inmobiliaria_app/regiones/1/
```

### Validaciones y códigos de respuesta

- El **RUT** debe tener formato `12345678-5` (sin puntos) y dígito verificador válido (módulo 11).
- Precio, superficie y monto deben ser mayores a cero.
- Un contrato de arriendo requiere fecha de término, y esta no puede ser anterior al inicio.
- Las fechas se envían como `dd-mm-aaaa` (por ejemplo `01-03-2026`); también se acepta el formato ISO.
- Crear un registro duplicado o con datos inválidos responde **400**.
- Eliminar un registro con registros asociados responde **409** (no se pierde información por cascada).

> Orden sugerido para crear datos: región, comuna, tipo de propiedad, propietario, propiedad. Para un contrato se necesitan además un cliente y un agente.

---

## 13. Solución de problemas

| Problema | Solución |
|---|---|
| Error al instalar `mysqlclient` | `sudo pacman -S base-devel pkgconf mariadb-libs` |
| `externally-managed-environment` | Activar el entorno virtual antes de usar `pip` |
| `Can't connect to local MySQL server` | `sudo systemctl start mariadb` |
| `Access denied for user` | La contraseña del `.env` no coincide con la de MariaDB |
| `UndefinedValueError: SECRET_KEY` | El `.env` no está junto a `manage.py` |
| `Table doesn't exist` | Ejecutar `python manage.py migrate` |

Para actualizar las dependencias tras instalar una librería nueva: `pip freeze > requirements.txt`.

---

## Autor

Erik Jara - Evaluación N.° 2, Programación Backend.