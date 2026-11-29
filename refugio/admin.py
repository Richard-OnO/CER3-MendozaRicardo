from django.contrib import admin
from .models import Especie, Mascota

@admin.register(Especie)
class EspecieAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre')
    search_fields = ('nombre',)


@admin.register(Mascota)
class MascotaAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'especie', 'sexo', 'edad_aproximada')
    list_filter = ('especie', 'sexo')
    search_fields = ('nombre', 'descripcion')