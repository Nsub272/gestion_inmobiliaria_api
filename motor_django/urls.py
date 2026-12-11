"""
URL configuration for motor_django project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path, re_path
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions

from gestion_inmobiliaria_app import views_web

# Documentación automática de la API (Swagger y ReDoc con drf-yasg).
# La documentación se puede ver sin sesión; los endpoints siguen exigiendo
# sesión iniciada y permisos, así que "Try it out" sin login responde 403.
schema_view = get_schema_view(
    openapi.Info(
        title="API de Gestión Inmobiliaria",
        default_version="v1",
        description=(
            "API REST de CasaNova Inmobiliaria: regiones, comunas, tipos de propiedad, "
            "propietarios, clientes, agentes, propiedades y contratos. "
            "Requiere sesión iniciada y permisos de modelo de Django."
        ),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('', views_web.inicio, name='inicio'),
    path('propiedades/', views_web.catalogo, name='catalogo'),
    path('propiedades/<int:pk>/', views_web.detalle_propiedad, name='detalle_propiedad'),
    # Autenticación con sesiones de Django (plantilla: registration/login.html)
    path('login/', auth_views.LoginView.as_view(redirect_authenticated_user=True), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),  # solo acepta POST
    path('gestion/', include('gestion_inmobiliaria_app.urls_crud')),
    path('admin/', admin.site.urls),
    # Documentación de la API
    re_path(r'^swagger(?P<format>\.json|\.yaml)$', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    path('gestion_inmobiliaria_app/', include('gestion_inmobiliaria_app.urls')),
]