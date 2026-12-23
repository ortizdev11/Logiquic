import json
import logging
import secrets

import redis
from django.http import JsonResponse

from .registro import moduloDeRegistro, creadorRefreseh
from .validacion import eliminarCodigo, limitadorDeUso

logger = logging.getLogger(__name__)


def respuestaError(mensaje, estado):
    return JsonResponse({'error': mensaje}, status=estado)


def leerDatosDelCodigo(request):
    """Devuelve (email, codigo) ya limpios, o un JsonResponse si algo está mal."""
    try:
        datos = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return respuestaError('el cuerpo de la petición no es un JSON válido.', 400)

    if not isinstance(datos, dict):
        return respuestaError('Formato de datos incorrecto.', 400)

    email = datos.get('email')
    codigo = datos.get('codigo')

    if not isinstance(email, str) or not isinstance(codigo, str):
        return respuestaError('Datos incorrectos.', 400)

    email = email.strip().lower()
    codigo = codigo.strip()

    if not email:
        return respuestaError('Debes proporcionar tu correo.', 400)

    if not codigo:
        return respuestaError('Escribe el código que te enviamos.', 400)

    return email, codigo


def validacionCodigo(request):
    if request.method != "POST":
        return respuestaError('método no permitido. Usa POST.', 405)

    resultado = leerDatosDelCodigo(request)

    if isinstance(resultado, JsonResponse):
        return resultado

    email, codigoUsuario = resultado

    claveUsuario = f"usuario:{email}"
    claveCodigo = f"codigoDeVerificacion:{email}"
    claveLimite = f"limite:{email}"

    #Leer lo que hay guardado en Redis
    try:
        conexion = redis.Redis(
            host="localhost",
            port=6379,
            decode_responses=True,
            socket_connect_timeout=5,
            socket_timeout=5,
        )
        datosGuardados = conexion.get(claveUsuario)
        codigoReal = conexion.get(claveCodigo)

    except redis.exceptions.RedisError:
        logger.exception("Redis falló al verificar el código.")
        return respuestaError('hubo un problema en el servidor. Intenta más tarde.', 503)

    if datosGuardados is None:
        return respuestaError('No encontramos tu registro. Vuelve a registrarte.', 400)

    if codigoReal is None:
        return respuestaError('El código expiró. Pide uno nuevo.', 400)

    try:
        datosUsuario = json.loads(datosGuardados)
    except json.JSONDecodeError:
        logger.exception("Los datos pendientes de %s están dañados.", email)
        return respuestaError('Vuelve a intentar el registro.', 400)

    # Límite de intentos (solo gasta uno si el código no está vacío)
    limite = limitadorDeUso(conexion, claveLimite, 3600)

    if isinstance(limite, JsonResponse):
        return limite

    if not limite:
        return respuestaError('Demasiados intentos. Espera un rato.', 429)

    # Comparar el código (compare_digest compara sin dar pistas por tiempo)
    if not secrets.compare_digest(codigoUsuario.encode(), codigoReal.encode()):
        return JsonResponse({
            'error': 'Código incorrecto.',
            'cuentaVerificada': False,
        }, status=400)

    # crear la cuenta y limpiar Redis
    cliente = moduloDeRegistro(
        datosUsuario.get('username'),
        email,
        datosUsuario.get('password'),
    )

    eliminarCodigo(conexion, claveCodigo)
    eliminarCodigo(conexion, claveLimite)
    eliminarCodigo(conexion, claveUsuario)

    if cliente is None:
        return respuestaError('no se puede crear cuenta.', 400)

    return creadorRefreseh(cliente)