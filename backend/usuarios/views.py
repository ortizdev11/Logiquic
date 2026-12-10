from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from django.http import JsonResponse
import json
import string
import random
def moduloDeRegistro(usuario, email, contraseña):
    cliente = User.objects.create_user(
        username = usuario.strip(),
        email = email.lower().strip(),
        password = contraseña.strip()
    )
    return cliente

def creadorUsuarioAleatorio():
    caracteristica = string.ascii_lowercase + string.digits

    for _ in range(10):

        usuario = "".join(random.choices(caracteristica, k=9))

        existe = User.objects.filter(
            username = usuario
        ).exists()

        if not existe:
            
            return usuario
# Create your views here.
def creadorCuentas(datos):
    if datos.get('email') != None and datos.get('contraseña') != None: 
        if  datos.get('email').strip() != "" and datos.get('contraseña').strip() != "":
            
            emailExiste = User.objects.filter(
                email = datos.get('email').lower().strip(),
            ).exists()


            if datos.get('usuario') == None or  datos.get('usuario').strip() == "":
            
                if emailExiste:
                    
                    return{
                        'error':'no se puede crear cuenta.'
                    }, 400 
                
                else: 

                    usuario = creadorUsuarioAleatorio()
                    if usuario is not None:
                        cliente = moduloDeRegistro(usuario, datos.get('email'), datos.get('contraseña'))
                    else:
                    
                        return{
                            "error":"no se puede crear cuenta."
                        }, 503
            
            else:
                usuarioExiste =  User.objects.filter(
                                username= datos.get('usuario').strip()
                            ).exists()
            
                if usuarioExiste: 

                    return{
                        "error":"no se puede crear cuenta."
                    }, 400
            
                else:
                    if emailExiste:

                        return{
                             "error":"no se puede crear cuenta."
                        }, 400
                    
                    else:
                        cliente = moduloDeRegistro(datos.get('usuario'), datos.get('email'), datos.get('contraseña') )

            return {
                'usuario': cliente.username,
                'email': cliente.email
            }, 201
        
        else:
            
            return{
            'error':'no se pudo crear la cuenta. Intenta más tarde'
        }, 400

    else:

        return{
            'error':'no se pudo crear la cuenta. Intenta más tarde'
        }, 400

def IngresoCuenta(datos):
    if datos.get('email' ) != None and datos.get('contraseña') != None:
        if datos.get('email').strip() != "" and datos.get('contraseña').strip():
            try:

                cliente = User.objects.get(email = datos.get('email').lower().strip())

                usuario = authenticate(
                    username = cliente.username,
                    password = datos.get('contraseña').strip()
                )

                if usuario != None:

                    return {
                        'usuario':usuario.username,
                        'email': usuario.email,
                    }, 200
                 
                else:

                    return {
                        'error':"credenciales incorrectas"
                    }, 401
                 
            except User.DoesNotExist:
                
                return {
                    "error": "credenciales incorrectas"
                }, 401 
        else:
            
            return {
                 "error": "credenciales incorrectas"
            }, 401

    else:
        
        return {
            "error": "credenciales incorrectas"
        }, 401

def login(request):

    if request.method == "POST":

        try:
            datos = json.loads(request.body)

        except json.JSONDecodeError:
            return JsonResponse({
                'error': 'el cuerpo de la petición no es un JSON válido.'
            }, status=400)

        cuerpo, codigo = IngresoCuenta(datos)
        return JsonResponse(cuerpo, status=codigo)

    else:
        return JsonResponse({
            'error': 'método no permitido. Usa POST.'
        }, status=405)


def registro(request):

    if request.method == "POST":

        try:
            datos = json.loads(request.body)

        except json.JSONDecodeError:
            return JsonResponse({
                'error': 'el cuerpo de la petición no es un JSON válido.'
            }, status=400)

        cuerpo, codigo = creadorCuentas(datos)
        return JsonResponse(cuerpo, status=codigo)

    else:
        return JsonResponse({
            'error': 'método no permitido. Usa POST.'
        }, status=405)