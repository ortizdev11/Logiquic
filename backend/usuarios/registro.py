import string
import json
import redis
import random
from django.db import IntegrityError
from django.http import JsonResponse
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import User
from .tokens import creadorDeJWT
from .validacion import verificacionDatos, verificadorEmail

#usa esta funcion siempre con la contraseña cifrada(make_password)
def moduloDeRegistro(usuario, gmail, password):

    try:
        cliente = User.objects.create(
            username = usuario,
            email = gmail,
            password = password
        )
        return cliente
    except IntegrityError:
        return None
    
def creadorUsuarioAleatorio():
    caracteristica = string.ascii_lowercase + string.digits

    for _ in range(10):

        usuario = "".join(random.choices(caracteristica, k=9))

        existe = User.objects.filter(
            username = usuario
        ).exists()

        if not existe:
            return usuario

def creadorRefreseh(cliente):
    refresh = creadorDeJWT(cliente)

    respuesta = JsonResponse({
        'id': cliente.id,
        'usuario': cliente.username,
        'email': cliente.email,
        'acceso': refresh['access'],
        'cuentaVerificada':True
    }, status = 201)

    respuesta.set_cookie(
        key='Refresh_Token',
        value= refresh['refresh'],
        httponly=True,
        secure = False,
        samesite='Lax',
        max_age=  1728000
    )

    return respuesta
def creadorCuentas(usuario, email, password):
    emailExiste = User.objects.filter(
        email = email,
    ).exists()

    conexion = redis.Redis(
        host = "localhost",
        port = 6379,
        decode_responses=True,
        socket_connect_timeout=5,
        socket_timeout=5,
    )

    if usuario == None or  usuario == "":
            
        if emailExiste:
                    
            return JsonResponse({
                'verificacion': False,
                'error':'no se puede crear cuenta.'
            }, status = 400) 
                
        else: 

            nombreAlaterio = creadorUsuarioAleatorio()
                    
            if nombreAlaterio is None:        
                return JsonResponse({
                    "verificacion": False,
                    "error":"no se puede crear cuenta."
                }, status = 503)
            else:
                datosPendientes = {
                    'username': nombreAlaterio,
                    'email': email,
                    'password': make_password(password) #se vuelve la contraseña en hash 
                }
                conexion.set(f"usuario:{email}", json.dumps(datosPendientes), ex= 1800)
                verificadorEmail(email)
                return JsonResponse({
                    'verificacion': True
                }, status = 200)
            
    else:
        usuarioExiste =  User.objects.filter(
            username= usuario
        ).exists()
            
        if usuarioExiste: 

            return JsonResponse({
                'verificacion': False,
                "error":"no se puede crear cuenta."
            }, status = 400)
            
        else:
            if emailExiste:

                return JsonResponse({
                    'verificacion': False,
                    "error":"no se puede crear cuenta."
                }, status = 400)
                    
            else:
                #aqui se configura lo de verficacion de email
                datosPendientes = {
                    'username': usuario,
                    'email': email,
                    'password': make_password(password)
                }

                conexion.set(f"usuario:{email}",  json.dumps(datosPendientes), ex=1800)
                verificadorEmail(email)
                return JsonResponse({
                    'verificacion': True
                    }, status = 200)

def envioDeCuentaNueva (request):

    tipo = verificacionDatos(request, "registro")

    if isinstance(tipo, JsonResponse):
        return tipo
    else:
        usuario = tipo[0].strip()
        email = tipo[1].strip().lower()
        password = tipo[2]

        return creadorCuentas(usuario, email, password)