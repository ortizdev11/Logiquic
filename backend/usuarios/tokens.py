from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from django.contrib.auth.models import User
from django.http import JsonResponse


def creadorDeJWT(usuario):
    refresh = RefreshToken.for_user(usuario)

    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh)
    }


def refrescar(request):
    if request.method != "POST":
        return JsonResponse(
            {'error': 'Método no permitido. Usa POST.'},
            status=405
        )

    token = request.COOKIES.get("Refresh_Token")

    return renovarAcceso(token)


def renovarAcceso(token):
    if not token:
        return JsonResponse(
            {'error': 'Sesión no válida.'},
            status=401
        )

    try:
        refresh = RefreshToken(token)

        usuario_id = refresh['user_id']

        usuario = User.objects.get(id=usuario_id)

        if not usuario.is_active:
            return JsonResponse(
                {'error': 'Esta cuenta está desactivada.'},
                status=403
            )

        acceso = str(refresh.access_token)

        return JsonResponse(
            {'acceso': acceso},
            status=200
        )

    except (TokenError, User.DoesNotExist, KeyError, ValueError):
        return JsonResponse(
            {'error': 'Sesión no válida o expirada.'},
            status=401
        )