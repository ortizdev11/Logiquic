from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
import logging
import redis
from django.http import JsonResponse
from .tokens import creadorDeJWT
from .validacion import eliminarCodigo, verificacionDatos, mensajeDeEmail, limitadorDeUso

logger = logging.getLogger(__name__)

def IngresoCuenta(email, password):
    conexion = redis.Redis(host="localhost", port=6379, decode_responses=True)
    clave = f"limiteLogin:{email}"

    #Gasta un intento y bloquea si ya no quedan
    limite = limitadorDeUso(conexion, clave, 900)

    if isinstance(limite, JsonResponse):
        return limite

    if not limite:
        return JsonResponse({'error': 'Demasiados intentos. Espera unos minutos.'}, status=429)

    #Revisa las credenciales
    cliente = User.objects.filter(email=email).first()
    usuario = None

    if cliente:
        usuario = authenticate(username=cliente.username, password=password)

    if usuario is None:
        return JsonResponse({'error': 'credenciales incorrectas'}, status=401)

    #Entró bien: reinicia el contador
    eliminarCodigo(conexion, clave)

    refresh = creadorDeJWT(usuario)

    respuesta = JsonResponse({
        'id': usuario.id,
        'usuario': usuario.username,
        'email': usuario.email,
        'acceso': refresh['access'],
        'is_active': usuario.is_active,
    }, status=200)

    respuesta.set_cookie(
        key='Refresh_Token',
        value=refresh['refresh'],
        httponly=True,
        secure=False,
        samesite='Lax',
        max_age=1728000,
    )

    try:
        mensajeDeEmail(email)
    except Exception:
        logger.exception("No se pudo enviar la alerta de inicio de sesión.")

    return respuesta

def envioDeCuenta(request):

    tipo = verificacionDatos(request, 'login')

    if not isinstance(tipo, JsonResponse):
        email = tipo[0].strip().lower()
        password =  tipo[1]
    else:
        return tipo

    return IngresoCuenta(email, password)