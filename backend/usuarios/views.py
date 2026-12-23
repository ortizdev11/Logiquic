from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from .registro import envioDeCuentaNueva
from .login import envioDeCuenta
from .tokens import refrescar
from .creadorCuenta import validacionCodigo
from .perfil import mostradorDatos

"""Sí, es una decisión razonable, con una condición: déjala anotada,
 no olvidada. Llevas todo el día puliendo, tienes registro y login 
 funcionando con tokens, y lo que falta es endurecer casos que tu 
 React no produce.
 Avanzar a conectar el frontend te va a enseñar más ahora."""

@csrf_exempt
def login(request):
    return envioDeCuenta(request)

"""Pendientes que sí son de seguridad
password sin validar en el servidor. Alguien saltándose React puede registrar una password de 1 carácter, 
y esa cuenta se adivina en segundos. Django trae validate_password, que aplica las reglas de AUTH_PASSWORD_VALIDATORS, pero create_user no lo llama solo.
La cookie del refresh. Le falta samesite='Lax', que reduce el riesgo de que otra página use tu cookie sin que lo sepas. 
Y secure=True cuando publiques con HTTPS, para que la cookie nunca viaje por una conexión sin cifrar.
@csrf_exempt. Es seguro solo mientras pruebas. Quitarlo es una decisión de seguridad que tomas más adelante.
Sin límite de intentos en el login. Hoy alguien podría probar miles de passwords contra un email. Se resuelve con
rate limiting (limitar intentos por minuto). Lo dejaría para cuando ya publiques."""

@csrf_exempt
def registro(request):
    return envioDeCuentaNueva(request)

@csrf_exempt
def refresh(request):
   return refrescar(request)


@csrf_exempt
def enviarCodigo(request):
    return 

@csrf_exempt
def verificarCodigo(request):
    return validacionCodigo(request)

@api_view(["GET"]) #solo acepta method get si es post 405
@authentication_classes([JWTAuthentication])# pregunta quién eres si el token es válido es request.user si no devuelve 401
@permission_classes([IsAuthenticated])# pregunta "¿sé quién eres?". Si eres anónimo, responde 401 y tu función no se ejecuta.
def enviadorPerfil(request):
    return mostradorDatos(request)

"""
Lo que falta en el backend
1.Endpoint de login. Aún no me has pasado el código.
2.Endpoint de refresh. Lee la cookie Refresh_Token y devuelve un access token nuevo. Sin esto, cuando el access caduque (a los 5 minutos), el usuario queda fuera.
3.Endpoint de logout. Borra la cookie.
4.Verificación del código del correo, con límite de intentos, y que el registro exija el correo verificado.
5.El IntegrityError del mensaje anterior.
6.CORS y cookies entre dominios. React y Django corren en puertos distintos (por ejemplo 5173 y 8000), así que el navegador los trata como orígenes diferentes. Para que la cookie viaje, el backend debe permitir ese origen con credenciales (busca django-cors-headers y CORS_ALLOW_CREDENTIALS), y en React cada fetch necesita credentials: "include".
7.CSRF, que ya te mencioné: si no lo manejas, tus POST darán 403.
"""