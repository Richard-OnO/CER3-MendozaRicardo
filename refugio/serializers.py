from rest_framework import serializers
from .models import Mascota

class MascotaSerializer(serializers.ModelSerializer):
    url = serializers.HyperlinkedIdentityField(view_name='api_detalle_mascota',lookup_field='pk')

    class Meta:
        model = Mascota
        fields = ['url', 'id', 'nombre', 'descripcion', 'sexo','edad_aproximada', 'imagen', 'especie', 'raza']