from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('catalogo/', views.lista_mascotas, name='catalogo'),
    path('mascota/<int:pk>/', views.detalle_mascota, name='detalle_mascota'),
    path('login/', views.iniciar_sesion, name='login'),
    path('logout/', views.cerrar_sesion, name='logout'),
    path('registro/', views.registrar_usuario, name='registro'),
    path('favoritos/', views.lista_favoritos, name='favoritos'),
    path('favoritos/agregar/<int:pk>/', views.agregar_favorito, name='agregar_favorito'),
    path('favoritos/quitar/<int:pk>/', views.quitar_favorito, name='quitar_favorito'),
    path('gestion/', views.gestion_mascotas, name='gestion'),
    path('gestion/agregar/', views.formulario_mascota, name='agregar_mascota'),
    path('gestion/editar/<int:pk>/', views.formulario_mascota, name='editar_mascota'),
    path('gestion/eliminar/<int:pk>/', views.eliminar_mascota, name='eliminar_mascota'),
]