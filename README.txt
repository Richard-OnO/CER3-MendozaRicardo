#Requisitos previos
 -Python 3.13.2 o superior
 -un gestor de paquetes de python (como pip)

#instalacion y configuracion
   ```bash
   git clone https://github.com/Richard-OnO/CER3-MendozaRicardo.git
   cd TallerDjango

#Crear y activar el entorno virtual
 python -m venv venv
 venv\Scripts\activate

#instalar dependencias
 pip install -r requirements.txt

#Asegurar Keys
   crear un archivo llamado .env en la misma carpeta que manage.py y escribir dentro de ese archivo 
   
   DJANGO_SECRET_KEY=colocar_aqui_una_clave_secreta
   THE_DOG_API_KEY=colocar_aqui_la_clave_de_dog_api
   THE_CAT_API_KEY=colocar_aqui_la_clave_de_cat_api

#Aplicar migraciones de la base de datos
 python manage.py migrate

#crear el superusuario
 python manage.py createsuperuser

#iniciar el servidor 
 python manage.py runserver
