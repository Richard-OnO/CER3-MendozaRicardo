from django.db import models
from django.contrib.auth.models import User

class Especie(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True, null=True)
    id = models.AutoField(primary_key=True)

    def __str__(self):
        return self.nombre

class Mascota(models.Model):
    
    genero = [
    ('Macho','Macho'),
    ('Hembra','Hembra'),
    ]
    
    id = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()
    sexo = models.CharField(max_length=20, choices=genero)
    edad_aproximada = models.CharField(max_length=50) 
    imagen = models.URLField(help_text="URL de la imagen de la mascota")
    especie = models.ForeignKey(Especie, on_delete=models.CASCADE, related_name='mascotas')
    raza = models.CharField(max_length=100)
    
    def __str__(self):
        return f"{self.nombre} ({self.especie.nombre})"

class Favorito(models.Model):
    id = models.AutoField(primary_key=True)
    usuario = models.ForeignKey(User,on_delete=models.CASCADE,related_name='favoritos')
    mascota = models.ForeignKey(Mascota,on_delete=models.CASCADE,related_name='usuarios_favoritos')

    class Meta:
        unique_together = ('usuario', 'mascota')

    def __str__(self):
        return f"{self.usuario.username} - {self.mascota.nombre}"
