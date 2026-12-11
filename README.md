# Gestión Inmobiliaria - API REST con Django REST Framework

API REST para administrar una inmobiliaria: propiedades, propietarios, clientes, agentes y contratos de arriendo o venta. Cada recurso ofrece **CRUD completo** (GET, POST, PUT, PATCH y DELETE), un panel de gestión web, **autenticación con sesiones, permisos por grupos** y **documentación automática con Swagger y ReDoc**.

Proyecto acumulativo de **Programación Backend** (modalidad individual). Esta versión corresponde a la **Evaluación N.° 4: Seguridad, autenticación, permisos y documentación de APIs**, que incluye todo lo desarrollado en las evaluaciones anteriores.

| | |
|---|---|
| **Estudiante** | Erik Jara |
| **Docente** | Erick Bailey Rebolledo |
| **Sistema operativo** | Windows (instrucciones en este documento) y EndeavourOS / Arch Linux |
| **Base de datos** | MariaDB |

**Qué incluye esta versión**

- Modelo de datos de 8 entidades, migraciones y datos iniciales (fixtures).
- API REST con `ModelViewSet` y rutas del `DefaultRouter`.
- Panel de gestión (CRUD web) con vistas basadas en clases.
- Login y logout con las sesiones de Django.
- Vistas protegidas con `LoginRequiredMixin` y `PermissionRequiredMixin`.
- Grupos y permisos (`Administrador`, `Agente` y `Solo lectura`) creados con un comando.
- Documentación Swagger (`/swagger/`) y ReDoc (`/redoc/`) con drf-yasg.
- Credenciales y `SECRET_KEY` fuera del código, mediante `.env`.

---

## 1. Tecnologías

| Tecnología | Uso |
|---|---|
| Python 3.12+ | Lenguaje |
| Django | Framework web y sistema de autenticación con sesiones |
| Django REST Framework | Serializadores, ViewSets, Router y permisos |
| drf-yasg | Documentación automática Swagger y ReDoc |
| MariaDB + mysqlclient | Base de datos y driver de conexión |
| python-decouple | Lectura de variables de entorno desde `.env` |

---

## 2. Estructura del proyecto

```
.
├── manage.py
├── requirements.txt
├── sql.sql                        # Script SQL: base de datos, usuario y permisos
├── .env.example                   # Plantilla de variables de entorno (sin valores reales)
├── .env                           # Variables reales (NO se sube a GitHub)
├── README.md
├── motor_django/                  # Configuración del proyecto
│   ├── settings.py
│   └── urls.py                    # Sitio público, login/logout, panel, admin, Swagger/ReDoc e include de la API
└── gestion_inmobiliaria_app/      # Aplicación principal
    ├── models.py                  # Modelo de datos (8 modelos)
    ├── serializers.py             # Serializadores y validaciones
    ├── views.py                   # ModelViewSet por recurso (API REST) con permisos por modelo
    ├── views_web.py               # Vistas del sitio público (inicio, catálogo, detalle)
    ├── views_crud.py              # CRUD web con vistas basadas en clases (CBV), protegidas
    ├── forms.py                   # ModelForm con widgets personalizados
    ├── validators.py              # Validador de RUT compartido por formularios y API
    ├── urls.py                    # Rutas de la API mediante DefaultRouter
    ├── urls_crud.py               # Rutas del CRUD web (namespace «crud»)
    ├── admin.py
    ├── management/commands/
    │   └── crear_grupos.py        # Crea los grupos y sus permisos
    ├── templates/                 # Sitio público (base, inicio, catalogo, detalle, _ficha, 403, 404)
    │   ├── registration/
    │   │   └── login.html         # Pantalla de inicio de sesión
    │   └── crud/                  # Panel de gestión (base_crud, panel, lista, detalle, formulario, confirmar_eliminar)
    ├── fixtures/                  # Datos iniciales en JSON (regiones y tipos de propiedad)
    └── migrations/                # Migraciones de la base de datos
```

---

## 3. Requisitos previos

### Windows

Se necesitan Python, Git y MariaDB. Con `winget` (Windows 10/11) desde PowerShell:

```powershell
winget install Python.Python.3.12
winget install Git.Git
winget install MariaDB.Server
```

También se pueden descargar los instaladores desde python.org, git-scm.com y mariadb.org. Al instalar Python se debe marcar **«Add python.exe to PATH»**, y en MariaDB se define la contraseña del usuario `root`. Después de instalar, cerrar y volver a abrir PowerShell.

### EndeavourOS / Arch Linux

```bash
sudo pacman -Syu
sudo pacman -S python python-pip git base-devel pkgconf mariadb mariadb-libs
```

`mariadb-libs`, `base-devel` y `pkgconf` son necesarios para compilar `mysqlclient`.

---

## 4. Instalación

### Windows (PowerShell)

```powershell
git clone https://github.com/Nsub272/gestion_inmobiliaria_api.git
cd gestion_inmobiliaria_api

python -m venv venv
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned    # solo si PowerShell bloquea la activación
venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Linux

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

El script `sql.sql` crea la base de datos, el usuario y sus permisos. **Antes de ejecutarlo, abrirlo y reemplazar `CAMBIAR_CONTRASENA` por la contraseña real**, la misma que se pondrá en `DB_PASSWORD` dentro de `.env`. La contraseña real no debe subirse a GitHub.

```sql
CREATE DATABASE IF NOT EXISTS gestion_inmobiliaria_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'inmo_user'@'localhost' IDENTIFIED BY 'CAMBIAR_CONTRASENA';

GRANT ALL PRIVILEGES ON gestion_inmobiliaria_db.* TO 'inmo_user'@'localhost';

GRANT ALL PRIVILEGES ON `test\_gestion\_inmobiliaria\_db`.* TO 'inmo_user'@'localhost';

FLUSH PRIVILEGES;
```

### Windows

En PowerShell el operador `<` no funciona, por lo que se usa `Get-Content`. Ajustar la carpeta de MariaDB a la versión instalada:

```powershell
Get-Content sql.sql | & "C:\Program Files\MariaDB 13.1\bin\mariadb.exe" -u root -p
```

El servicio de MariaDB se instala y se inicia automáticamente.

### Linux

Inicializar el servidor (solo la primera vez), levantar el servicio y ejecutar el script:

```bash
sudo mariadb-install-db --user=mysql --basedir=/usr --datadir=/var/lib/mysql
sudo systemctl enable --now mariadb
sudo mariadb < sql.sql
```

### Comprobar

```bash
mariadb -u inmo_user -p -e "SHOW DATABASES;"
```

Debe aparecer `gestion_inmobiliaria_db`. En Windows se usa la ruta completa de `mariadb.exe`, igual que arriba.

---

## 6. Variables de entorno

Las credenciales y la `SECRET_KEY` **no están escritas en `settings.py`**: se leen desde el archivo `.env`, ubicado junto a `manage.py`. El repositorio incluye `.env.example` como plantilla, sin valores reales; el archivo `.env` está en `.gitignore` y no se sube.

Crear el `.env` a partir de la plantilla y completar los valores:

```powershell
Copy-Item .env.example .env        # Windows
```

```bash
cp .env.example .env               # Linux
```

```env
SECRET_KEY='clave_secreta_de_django'
DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=gestion_inmobiliaria_db
DB_USER=inmo_user
DB_PASSWORD='contraseña_real_de_la_base'
DB_HOST=localhost
DB_PORT=3306
```

| Variable | Descripción |
|---|---|
| `SECRET_KEY` | Clave secreta de Django. Debe ser única y no compartirse |
| `DEBUG` | `False` por defecto: oculta datos internos y muestra las páginas de error propias. `True` solo para depurar |
| `ALLOWED_HOSTS` | Hosts permitidos, separados por coma |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD` | Datos de conexión creados con `sql.sql` |
| `DB_HOST`, `DB_PORT` | Servidor y puerto de MariaDB |

Para generar una `SECRET_KEY` nueva:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

---

## 7. Migraciones y ejecución

```bash
python manage.py migrate
python manage.py loaddata regiones tipos_propiedad    # datos iniciales
python manage.py crear_grupos                         # grupos y permisos
python manage.py createsuperuser                      # usuario administrador
python manage.py runserver --insecure
```

`--insecure` permite que `runserver` sirva los archivos estáticos (panel `/admin/`, interfaz navegable de la API y Swagger) cuando `DEBUG=False`. Es solo para uso local.

El comando `loaddata` carga desde `gestion_inmobiliaria_app/fixtures/` las 16 regiones de Chile y 5 tipos de propiedad. Es seguro ejecutarlo más de una vez: no duplica registros.

Las migraciones del modelo ya están incluidas en `gestion_inmobiliaria_app/migrations/`. Si se modifica `models.py`:

```bash
python manage.py makemigrations
python manage.py migrate
```

| Sección | URL |
|---|---|
| Sitio público (bienvenida) | `http://127.0.0.1:8000/` |
| Inicio de sesión | `http://127.0.0.1:8000/login/` |
| Panel de gestión (CRUD web) | `http://127.0.0.1:8000/gestion/` |
| API (raíz del router) | `http://127.0.0.1:8000/gestion_inmobiliaria_app/` |
| Documentación Swagger | `http://127.0.0.1:8000/swagger/` |
| Documentación ReDoc | `http://127.0.0.1:8000/redoc/` |
| Panel de administración | `http://127.0.0.1:8000/admin/` |

---

## 8. Autenticación, grupos y permisos

### Inicio y cierre de sesión

Se usan las sesiones de Django, sin librerías externas.

| Acción | Ruta | Detalle |
|---|---|---|
| Iniciar sesión | `/login/` | `LoginView` de Django con la plantilla `registration/login.html` |
| Cerrar sesión | `/logout/` | `LogoutView`. **Solo acepta POST** (Django 5 en adelante), por eso el botón «Cerrar sesión» del menú es un formulario con `csrf_token` |

En `settings.py` se definen `LOGIN_URL`, `LOGIN_REDIRECT_URL` y `LOGOUT_REDIRECT_URL`. Si un usuario sin sesión entra a una ruta protegida, se le redirige a `/login/?next=<ruta>` y, tras ingresar, vuelve a la ruta solicitada.

### Protección de las vistas

**CRUD web (`views_crud.py`).** Todas las vistas heredan de `ProtegidoMixin`, que combina `LoginRequiredMixin` y `PermissionRequiredMixin`. El permiso se arma solo según la acción y el modelo, por ejemplo `gestion_inmobiliaria_app.change_propiedad`:

| Pantalla | Permiso requerido |
|---|---|
| Listado y detalle | `view_<modelo>` |
| Crear | `add_<modelo>` |
| Editar | `change_<modelo>` |
| Eliminar | `delete_<modelo>` |
| Panel `/gestion/` | Solo sesión iniciada; muestra únicamente las entidades que el usuario puede ver |

**API REST (`views.py`).** Todos los `ViewSet` usan `SessionAuthentication` y la clase `PermisosPorModelo`, que extiende `DjangoModelPermissions` para exigir también `view_<modelo>` en las lecturas (`GET`). En `settings.py` la API queda protegida por defecto con `IsAuthenticated`.

### Respuestas de acceso

| Situación | CRUD web | API |
|---|---|---|
| Sin sesión iniciada | Redirige a `/login/?next=...` | `403` con «Las credenciales de autenticación no se proveyeron» |
| Con sesión, sin el permiso | `403` con la página personalizada `403.html` | `403` con «Usted no tiene permiso para realizar esta acción» |
| Con sesión y permiso | Acceso normal | Acceso normal |

El superusuario tiene todos los permisos.

### Grupos

El comando `python manage.py crear_grupos` crea tres grupos y les asigna permisos de Django. Es repetible: se puede ejecutar varias veces y deja los grupos siempre iguales.

| Grupo | Permisos | Cantidad |
|---|---|---|
| **Administrador** | Ver, crear, editar y eliminar en las 8 entidades | 32 |
| **Agente** | Ver las 8 entidades; crear y editar propietarios, clientes, propiedades y contratos. No elimina | 16 |
| **Solo lectura** | Ver las 8 entidades | 8 |

### Usuarios de prueba

El repositorio **no contiene contraseñas**. Para probar el sistema:

1. Crear un superusuario con `python manage.py createsuperuser`.
2. Entrar a `/admin/` → **Usuarios** → **Añadir usuario**.
3. Asignar el usuario a un grupo (**Grupos** → ver y editar sus permisos), o darle permisos sueltos.

Para entrar al panel `/admin/`, el usuario debe tener marcada la opción **«Es staff»**. Para el sitio y la API basta con que el usuario esté activo.

---

## 9. Documentación de la API (Swagger y ReDoc)

La documentación se genera automáticamente a partir de los `ViewSet` y serializadores, con **drf-yasg**.

| Documentación | URL |
|---|---|
| Swagger UI | `/swagger/` |
| ReDoc | `/redoc/` |
| Esquema JSON | `/swagger.json` |
| Esquema YAML | `/swagger.yaml` |

La documentación se puede abrir sin iniciar sesión, pero los endpoints siguen protegidos: en Swagger, **Try it out** sin sesión responde `403`, y con sesión iniciada (por ejemplo desde `/login/`) responde según los permisos del usuario.

El botón de «logout» que Swagger muestra arriba a la derecha usa un enlace GET, que Django 6 rechaza con `405`. Para cerrar sesión se usa el botón del menú del sitio.

---

## 10. Sitio público y manejo de errores

El núcleo del proyecto es la API REST: todas las operaciones CRUD están disponibles mediante los endpoints generados por los `ModelViewSet`. Como complemento, se incluye un sitio web público de solo lectura que **no expone datos internos del backend**:

| Página | Ruta | Contenido |
|---|---|---|
| Inicio | `/` | Portada con buscador, propiedades recién publicadas, servicios y contacto |
| Catálogo | `/propiedades/` | Listado con filtros (tipo, comuna, dormitorios) y paginación |
| Detalle | `/propiedades/<id>/` | Características, precio y botón de consulta |

- Solo se muestran propiedades **habilitadas y en estado `DISPONIBLE`**.
- Del inmueble se publica únicamente la comuna y la región: nunca la dirección exacta ni los datos del propietario.
- Los precios se muestran en formato chileno (`$120.000.000` o `UF 3.500,50`).
- Las plantillas están en `gestion_inmobiliaria_app/templates/` y extienden `base.html`.
- El menú muestra «Ingresar» sin sesión, y con sesión el enlace «Gestión», el nombre de usuario y «Cerrar sesión».

### Errores

| Código | Situación |
|---|---|
| `400` | Datos inválidos o duplicados en la API (RUT incorrecto, precio negativo, fechas incoherentes) |
| `403` | Acceso denegado: la API responde en JSON y el sitio muestra la página personalizada `403.html` |
| `404` | Recurso inexistente: la API responde en JSON y el sitio muestra la página personalizada `404.html` |
| `409` | No se puede eliminar un registro con datos asociados (`PROTECT`) |

El proyecto se entrega con `DEBUG=False`, de modo que ninguna página de error muestra rutas ni información interna del servidor. Con `DEBUG=True` Django mostraría su pantalla técnica de depuración.

---

## 11. CRUD web con vistas basadas en clases

Complementa a la API REST con un panel de gestión construido con las herramientas nativas de Django. **Las 8 entidades** del modelo tienen sus 5 vistas:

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

Todas siguen el mismo patrón de rutas. El punto de entrada es `/gestion/`, que muestra un panel con el total de registros de cada entidad a la que el usuario tiene acceso.

**Cómo está organizado**

- **`views_crud.py`**: cinco clases base (`ListaBase`, `DetalleBase`, `CrearBase`, `EditarBase`, `EliminarBase`) que heredan de `ListView`, `DetailView`, `CreateView`, `UpdateView` y `DeleteView`, junto con `ProtegidoMixin` (sesión y permisos). Cada entidad define sus cinco clases indicando solo el modelo, el formulario y las columnas del listado.
- **`forms.py`**: un `ModelForm` por entidad, con los campos expuestos de forma explícita y widgets personalizados: `TextInput`, `NumberInput`, `EmailInput`, `DateInput`, `Select`, `Textarea` y `CheckboxInput`, con atributos HTML como `class`, `placeholder`, `rows`, `min` y `step`.
- **`urls_crud.py`**: registra las 40 rutas con el namespace `crud` (por ejemplo `crud:region_lista`).
- **Plantillas** (`templates/crud/`): `lista.html`, `detalle.html`, `formulario.html` y `confirmar_eliminar.html` se reutilizan para todas las entidades.

**Comportamiento**

- La eliminación siempre pide **confirmación previa**.
- Si un registro tiene datos asociados (por ejemplo una región con comunas), no se elimina y se muestra un mensaje de error.
- Los formularios validan el RUT (módulo 11), los montos y precios positivos y la coherencia de fechas en contratos. El validador del RUT está en `validators.py` y lo usan tanto los formularios como la API.
- El menú lateral solo muestra las entidades que el usuario tiene permiso de ver.

---

## 12. Arquitectura de la API

| Componente | Archivo | Función |
|---|---|---|
| Modelos | `models.py` | Clases que el ORM mapea a tablas de MariaDB |
| Serializadores | `serializers.py` | `ModelSerializer`: convierten modelos a JSON y validan los datos |
| ViewSets | `views.py` | `ModelViewSet`: implementan el CRUD completo de cada modelo, con `SessionAuthentication` y permisos por modelo |
| Rutas | `urls.py` | `DefaultRouter`: genera los endpoints de cada ViewSet |
| Formularios | `forms.py` | `ModelForm` con campos explícitos y widgets personalizados |
| Vistas CBV | `views_crud.py` | Vistas genéricas de cada entidad, protegidas con `LoginRequiredMixin` y `PermissionRequiredMixin` |
| Rutas del CRUD web | `urls_crud.py` | Registra las 40 rutas del panel de gestión |
| Grupos | `management/commands/crear_grupos.py` | Crea los grupos y asigna sus permisos |
| Rutas raíz | `motor_django/urls.py` | Sitio público, login/logout, panel, admin, Swagger/ReDoc e `include()` de la API |

---

## 13. Modelo de datos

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

## 14. Endpoints

Todos los recursos cuelgan de `/gestion_inmobiliaria_app/` y **requieren sesión iniciada y el permiso correspondiente**:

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

| Método | Ruta | Acción | Permiso |
|---|---|---|---|
| `GET` | `<ruta base>/` | Listar | `view_<modelo>` |
| `POST` | `<ruta base>/` | Crear | `add_<modelo>` |
| `GET` | `<ruta base>/{id}/` | Obtener uno | `view_<modelo>` |
| `PUT` | `<ruta base>/{id}/` | Actualizar completo | `change_<modelo>` |
| `PATCH` | `<ruta base>/{id}/` | Actualizar parcialmente | `change_<modelo>` |
| `DELETE` | `<ruta base>/{id}/` | Eliminar | `delete_<modelo>` |

Además, todas las listas aceptan `?search=texto` y `?ordering=campo`.

### Cómo probar la API

La forma más sencilla es iniciar sesión en `/login/` y usar la interfaz navegable de DRF (`/gestion_inmobiliaria_app/`) o **Swagger** (`/swagger/`), que reutilizan la sesión y el token CSRF. Sin sesión, cualquier petición responde `403`:

```bash
curl -i http://127.0.0.1:8000/gestion_inmobiliaria_app/regiones/
```

```
HTTP/1.1 403 Forbidden
{"detail":"Las credenciales de autenticación no se proveyeron."}
```

### Validaciones y códigos de respuesta

- El **RUT** debe tener formato `12345678-5` (sin puntos) y dígito verificador válido (módulo 11).
- Precio, superficie y monto deben ser mayores a cero.
- Un contrato de arriendo requiere fecha de término, y esta no puede ser anterior al inicio.
- Las fechas se envían como `dd-mm-aaaa` (por ejemplo `01-03-2026`); también se acepta el formato ISO.
- Crear un registro duplicado o con datos inválidos responde **400**.
- Sin sesión, o sin el permiso necesario, responde **403**.
- Eliminar un registro con registros asociados responde **409** (no se pierde información por cascada).

> Orden sugerido para crear datos: región, comuna, tipo de propiedad, propietario, propiedad. Para un contrato se necesitan además un cliente y un agente.

---

## 15. Solución de problemas

| Problema | Solución |
|---|---|
| Error al instalar `mysqlclient` en Linux | `sudo pacman -S base-devel pkgconf mariadb-libs` |
| `externally-managed-environment` | Activar el entorno virtual antes de usar `pip` |
| PowerShell bloquea `Activate.ps1` | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `mariadb` no se reconoce en Windows | Usar la ruta completa: `& "C:\Program Files\MariaDB 13.1\bin\mariadb.exe"` |
| `<` no funciona en PowerShell | Usar `Get-Content sql.sql \| & "...\mariadb.exe" -u root -p` |
| `Can't connect to local MySQL server` | Linux: `sudo systemctl start mariadb`. Windows: iniciar el servicio de MariaDB |
| `Access denied for user` | La contraseña del `.env` no coincide con la de MariaDB |
| `UndefinedValueError: SECRET_KEY` | El `.env` no está junto a `manage.py` |
| `Table doesn't exist` | Ejecutar `python manage.py migrate` |
| `No module named 'pkg_resources'` | `pip install setuptools` |
| `405` al cerrar sesión | El logout solo acepta POST: usar el botón «Cerrar sesión» del menú |
| `403` al abrir una pantalla | El usuario no tiene el permiso necesario: asignarlo a un grupo en `/admin/` |
| No aparecen los grupos | Ejecutar `python manage.py crear_grupos` (después de `migrate`) |
| Falla `pip install -r requirements.txt` | Verificar que el archivo esté en UTF-8 o ASCII, no UTF-16 |

Para actualizar las dependencias tras instalar una librería nueva:

```powershell
pip freeze | Out-File -Encoding ascii requirements.txt    # Windows
```

```bash
pip freeze > requirements.txt                              # Linux
```

---

## Autor

Erik Jara - Programación Backend (evaluaciones 2, 3 y 4).