from rest_framework import generics, permissions
from .models import Mascota
from .serializers import MascotaSerializer

class PermisoStaffOConsulta(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True

        return request.user.is_authenticated and request.user.is_staff

class ListaCrearMascotasAPI(generics.ListCreateAPIView):
    queryset = Mascota.objects.all()
    serializer_class = MascotaSerializer
    permission_classes = [PermisoStaffOConsulta]

class DetalleMascotaAPI(generics.RetrieveUpdateDestroyAPIView):
    queryset = Mascota.objects.all()
    serializer_class = MascotaSerializer
    permission_classes = [PermisoStaffOConsulta]