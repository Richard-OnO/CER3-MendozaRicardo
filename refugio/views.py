from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Mascota, Especie, Favorito

class RegistroForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        fields = ('username','first_name','last_name','email',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['first_name'].required = True
        self.fields['last_name'].required = True
        self.fields['email'].required = True

        for campo in self.fields.values():
            campo.widget.attrs.update({'class': 'form-control form-control-lg'})

def home(request):
    return render(request, 'refugio/home.html')

def lista_mascotas(request):
    especie_id = request.GET.get('especie')
    
    if especie_id:
        mascotas = Mascota.objects.filter(especie_id=especie_id)
    else:
        mascotas = Mascota.objects.all()
        
    especies = Especie.objects.all()
    return render(request, 'refugio/catalogo.html', {'mascotas': mascotas, 'especies': especies})

def detalle_mascota(request, pk):
    mascota = get_object_or_404(Mascota, pk=pk) 
    es_favorita= False
    if request.user.is_authenticated:
        es_favorita =Favorito.objects.filter(usuario=request.user, mascota=mascota).exists()
    return render(request, 'refugio/detalle_mascota.html', {'mascota': mascota,'es_favorita':es_favorita})

def iniciar_sesion(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            usuario = form.get_user()
            login(request, usuario)
            return redirect('home')
    else:
        form = AuthenticationForm()
    for campo in form.fields.values():
        campo.widget.attrs.update({'class': 'form-control form-control-lg'})
    return render(request, 'refugio/login.html', {'form': form})

def cerrar_sesion(request):
    if request.method == 'POST':
        logout(request)
        return redirect('home')
    return redirect('home')


def registrar_usuario(request):
    if request.method == 'POST':
        form = RegistroForm(request.POST)

        if form.is_valid():
            usuario = form.save()
            login(request, usuario)
            messages.success(request, 'Tu cuenta fue creada correctamente')
            return redirect('home')
    else:
        form = RegistroForm()

    return render(request, 'refugio/registro.html', {'form': form})

@login_required(login_url='login')
def gestion_mascotas(request):
    return render(request, 'refugio/gestion.html')

@login_required(login_url= 'login')
def agregar_favorito(request,pk):
    if request.method == 'POST':
        mascota = get_object_or_404(Mascota, pk=pk)
        Favorito.objects.get_or_create(usuario=request.user, mascota=mascota)
    return redirect('detalle_mascota', pk=pk)   

@login_required(login_url= 'login')
def quitar_favorito(request,pk):
    if request.method == 'POST':
        mascota = get_object_or_404(Mascota,pk=pk)
        Favorito.objects.filter(usuario=request.user, mascota=mascota).delete()
    return redirect('detalle_mascota', pk=pk)

@login_required(login_url= 'login')
def lista_favoritos(request):
    lista = Favorito.objects.filter(usuario=request.user).select_related('mascota','mascota__especie')
    return render(request, 'refugio/favoritos.html',{'lista_de_favoritos':lista})