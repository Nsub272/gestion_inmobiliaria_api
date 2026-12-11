from django.contrib import admin
from django.contrib.auth import views as auth_views      # <- AGREGAR
from django.urls import path, include
from gestion_inmobiliaria_app import views_web

urlpatterns = [
    path('', views_web.inicio, name='inicio'),
    path('propiedades/', views_web.catalogo, name='catalogo'),
    path('propiedades/<int:pk>/', views_web.detalle_propiedad, name='detalle_propiedad'),
    path('login/', auth_views.LoginView.as_view(redirect_authenticated_user=True), name='login'),   # <- AGREGAR
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),                                # <- AGREGAR
    path('gestion/', include('gestion_inmobiliaria_app.urls_crud')),
    path('admin/', admin.site.urls),
    path('gestion_inmobiliaria_app/', include('gestion_inmobiliaria_app.urls')),
]