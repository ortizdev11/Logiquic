from django.http import JsonResponse
import json
import logging
from .id_lenguajes import lenguajes

logger = logging.getLogger(__name__)

def detectorLenguaje(lemguaje):
    for lenguaje in lenguajes:
        if lenguaje['lenguaje'] == lemguaje:
            return lenguaje['id']
    return None
def validacion(request):
    if request.method == "POST":
        try:
            datos = json.loads(request.body)
        except(json.JSONDecodeError, UnicodeDecodeError):
            return JsonResponse({
                'error': 'el cuerpo de la petición no es un JSON válido.'
            }, status=400)
        
        lenguaje = datos.get('lenguaje')
        codigo = datos.get('codigo')
        

        if not isinstance(lenguaje, str) or not isinstance(codigo, str):
            return JsonResponse({
                'error': 'Datos incorrectos.'
            }, status=400)

        lenguaje = lenguaje.strip().lower()
        codigo = codigo.strip()

        if not isinstance(datos.get('casos'), list) or len(datos.get('casos')) < 5:
            return JsonResponse({
                'error':'hudo un problema en el servidor.'
            }, status=400)

        casos = datos.get('casos')

        if lenguaje == "" or codigo == "":
            return JsonResponse({
                'error': 'Datos incorrectos.'
            }, status=400)

        id_lenguaje = detectorLenguaje(lenguaje)

        if id_lenguaje is None:
            return JsonResponse({
                'error':'no se ha agregado aun ese lenguaje'
            }, status = 400)

        return id_lenguaje, codigo, casos
        
    else:
        return JsonResponse({
            'error': 'método no permitido. Usa POST.'
        }, status=405)

def ejecucion(request):
    resultado = validacion(request)

    if isinstance(resultado, JsonResponse):
        return resultado

    id_lenguaje, codigo, casos = resultado

    