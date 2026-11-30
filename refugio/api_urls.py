from django.urls import path
from .api_views import ListaCrearMascotasAPI, DetalleMascotaAPI

urlpatterns = [
    path('mascotas/', ListaCrearMascotasAPI.as_view(), name='api_mascotas'),
    path('mascotas/<int:pk>/', DetalleMascotaAPI.as_view(), name='api_detalle_mascota'),
]