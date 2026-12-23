from django.http import JsonResponse
def mostradorDatos(request):
    id = request.user.id
    usuario = request.user.username
    email = request.user.email

    cliente = {
        'id':id,
        'username': usuario,
        'email': email,
    }

    return JsonResponse({
        'cuenta': cliente
    })