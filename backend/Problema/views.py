from .models import Problemas
from django.http import JsonResponse
from .ejecutor.services import ejecucion
def enviadorProblemas(request):
    if request.method == "GET":
         
        problemas = Problemas.objects.all().order_by("-creado")[:9] #filtra solo los que tiene la dificultad que envio react y la ultima creada

        ejercicios =  list(problemas.values())
       
        return JsonResponse({"ejercicios": ejercicios})
    
    else:

        return JsonResponse(
            {
                "error": "HUbo un problema en el servidor. Intenta más tarde."
            }, status = 405
        )

def solucionProblema(request):
    return ejecucion(request)