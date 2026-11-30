from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.forms import ModelForm
import requests
import os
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

class MascotaForm(ModelForm):
    class Meta:
        model = Mascota
        fields = ['nombre','descripcion','sexo','edad_aproximada','imagen','especie','raza']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for campo in self.fields.values():
            campo.widget.attrs.update({'class': 'form-control'})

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


def consultar_api_razas(mascota):
    especie = mascota.especie.nombre.lower()
    raza = mascota.raza.strip()
    if raza.lower() in ['mestizo', 'mestiza', 'sin raza definida', 'criollo']:
        return None
    
    if 'perro' in especie:
        url = 'https://api.thedogapi.com/v1/breeds/search'
        clave = os.getenv('THE_DOG_API_KEY')
        fuente = 'The Dog API'

    elif 'gato' in especie:
        url = 'https://api.thecatapi.com/v1/breeds/search'
        clave = os.getenv('THE_CAT_API_KEY')
        fuente = 'The Cat API'

    else:
        return None

    if not clave:
        return None

    try:
        respuesta = requests.get(url,params={'q': raza},headers={'x-api-key': clave},timeout=10)
        respuesta.raise_for_status()
        resultados = respuesta.json()

        if not resultados:
            return None

        raza_encontrada = next(
            (
                r for r in resultados
                if r.get('name', '').strip().lower() == raza.lower()
            ),
            resultados[0]
        )

        peso = raza_encontrada.get('weight', {})
        altura = raza_encontrada.get('height', {})
        imagen = raza_encontrada.get('image', {})

        return {
            'fuente': fuente,
            'nombre': raza_encontrada.get('name'),
            'origen': raza_encontrada.get('origin'),
            'descripcion': raza_encontrada.get('description'),
            'temperamento': raza_encontrada.get('temperament'),
            'esperanza_vida': raza_encontrada.get('life_span'),
            'peso': peso.get('metric') if isinstance(peso, dict) else None,
            'altura': altura.get('metric') if isinstance(altura, dict) else None,
            'imagen': imagen.get('url') if isinstance(imagen, dict) else None,
        }

    except requests.RequestException:
        return None
    except (ValueError, AttributeError, TypeError):
        return None


def consultar_inaturalist(mascota):
    especie = mascota.especie.nombre.lower()
    raza = mascota.raza.strip().lower()

    if 'reptil' not in especie and 'camaleon' not in raza and 'camaleón' not in raza:
        return None

    nombres_cientificos = {'camaleón velado': 'Chamaeleo calyptratus','camaleon velado': 'Chamaeleo calyptratus', 'camaleón velado (del yemen)': 'Chamaeleo calyptratus','camaleon velado (del yemen)': 'Chamaeleo calyptratus',}

    nombre_busqueda = nombres_cientificos.get(raza, mascota.raza)

    try:
        respuesta = requests.get('https://api.inaturalist.org/v1/taxa', params={'q': nombre_busqueda,'rank': 'species','per_page': 5,'locale': 'es'}, timeout=10)
        respuesta.raise_for_status()
        resultados = respuesta.json().get('results', [])

        if not resultados:
            return None

        taxon = next(
            (
                t for t in resultados
                if t.get('name', '').lower() == nombre_busqueda.lower()
            ),
            resultados[0]
        )

        antepasados = taxon.get('ancestors', [])
        fotografia = taxon.get('default_photo') or {}

        def buscar_clasificacion(categoria):
            for antepasado in antepasados:
                if antepasado.get('rank') == categoria:
                    return antepasado.get('name')
            return None

        return {
            'nombre_cientifico': taxon.get('name'),
            'nombre_comun': taxon.get('preferred_common_name'),
            'clase': buscar_clasificacion('class'),
            'orden': buscar_clasificacion('order'),
            'familia': buscar_clasificacion('family'),
            'observaciones': taxon.get('observations_count'),
            'imagen': fotografia.get('medium_url'),
            'wikipedia': taxon.get('wikipedia_url'),
            'fuente': 'iNaturalist',
        }

    except requests.RequestException:
        return None
    except (ValueError, AttributeError, TypeError):
        return None

def detalle_mascota(request, pk):
    mascota = get_object_or_404(Mascota, pk=pk)

    es_favorita = False

    if request.user.is_authenticated:
        es_favorita = Favorito.objects.filter(
            usuario=request.user,
            mascota=mascota
        ).exists()

    informacion_raza = consultar_api_razas(mascota)
    informacion_reptil = consultar_inaturalist(mascota)

    return render(request, 'refugio/detalle_mascota.html', {
        'mascota': mascota,
        'es_favorita': es_favorita,
        'informacion_raza': informacion_raza,
        'informacion_reptil': informacion_reptil,
    })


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
@user_passes_test(lambda usuario: usuario.is_staff, login_url='home')
def gestion_mascotas(request):
    mascotas = Mascota.objects.select_related('especie').all()
    return render(request, 'refugio/gestion.html', {'mascotas': mascotas,'total_mascotas': mascotas.count() })


@login_required(login_url='login')
@user_passes_test(lambda usuario: usuario.is_staff, login_url='home')
def formulario_mascota(request, pk=None):
    if pk:
        mascota = get_object_or_404(Mascota, pk=pk)
    else:
        mascota = None
    if request.method == 'POST':
        form = MascotaForm(request.POST, instance=mascota)
        if form.is_valid():
            form.save()
            messages.success(request, 'Mascota guardada correctamente.')
            return redirect('gestion')
    else:
        form = MascotaForm(instance=mascota)
    return render(request, 'refugio/mascota_form.html', {'form': form,'mascota': mascota})

@login_required(login_url='login')
@user_passes_test(lambda usuario: usuario.is_staff, login_url='home')
def eliminar_mascota(request, pk):
    if request.method == 'POST':
        mascota = get_object_or_404(Mascota, pk=pk)
        mascota.delete()
        messages.success(request, 'Mascota eliminada correctamente.')
    return redirect('gestion')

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