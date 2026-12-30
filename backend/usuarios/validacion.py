from datetime import datetime
import secrets 
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import redis
import os
from dotenv import load_dotenv
import json
from django.http import JsonResponse
import logging

logger = logging.getLogger(__name__)

def limitadorDeUso(conexion,  clave, segundos):
    try:
        contador = 0
        conexion.set(clave, 5, ex= segundos, nx=True)
        contador = conexion.decr(clave)

        return contador >= 0
    
    except redis.exceptions.RedisError:
        logger.exception("el limitador de uso salio mal")
        return JsonResponse({
            'error':"hubo un problema en el servidor. Intenta mas tarde"
        }, status = 500)
    
def generadorCodigo():                   
    codigo = secrets.randbelow(900000) + 100000
    return codigo

def eliminarCodigo(conexion, clave):
    try:
        conexion.delete(clave)
    except redis.exceptions.RedisError:
        logger.exception("No se pudo eliminar el código de Redis.")

#falta terminar mensajeDeEmal el boton por el momento no sirve linea 93
def mensajeDeEmail(correo):
    load_dotenv()
    correo_emisor = os.getenv('EMAIL_HOST_USER')
    correo_destino = correo
    password = os.getenv('EMAIL_HOST_PASSWORD')

    dia = datetime.now()

    texto = """Se ha iniciado sesión en tu cuenta.
        Si fuiste tú, no tienes que hacer nada.
        Si no fuiste tú, revisa la seguridad de tu cuenta."""
    
    html = f"""
        <html>
            <body>
                <table width="100%" cellpadding="0" cellspacing="0">
                    <tr>
                        <td>
                            <h1>Alerta de seguridad</h1>
                            <p>Se ha iniciado sesión en tu cuenta.</p>
                        </td>
                    </tr>

                    <tr>
                        <td>
                            <h3>Información del inicio de sesión</h3>
                            <p>Fecha: {dia.strftime("%d/%m/%Y")}</p>
                            <p>Hora: {dia.strftime("%I:%M %p")}</p>
                        </td>
                    </tr>

                    <tr>
                        <td>
                            <h3>¿Si fuiste tú?</h3>
                            <p>Si fuiste tú, no hay problrma disfruta Logiquic.</p>
                            <h3>¿Si no fuiste tú?</h3>
                            <p>has click a este boton para cerrar sesion en todos dispositivo electronico y cambiar su contraseña.</p>
                        </td>
                    </tr>

                    <tr>
                        <td>
                            <a href="#" style="
                            display:inline-block;
                            background-color: #1459CC;
                            color: white;
                            border-radius:8%;
                            border: transparente;
                            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
                            padding: 0.8rem;
                            text-decoration: none;
                            text-align: center;
                            ">
                                Cerrar sesion
                            </a>
                        </td>
                    </tr>
                </table>
                <h5>Logiquic</h5>
            </body>
        </html>"""

    mensaje = MIMEMultipart("alternative")

    mensaje.attach(MIMEText(texto, "plain", "utf-8"))
    mensaje.attach(MIMEText(html, "html", "utf-8"))

    mensaje["Subject"] = "Código de verificación"
    mensaje["From"] = correo_emisor
    mensaje["To"] = correo_destino   

    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30)as servidor:
        servidor.login(correo_emisor, password)
        servidor.send_message(mensaje)
def verificadorEmail(correo):
    load_dotenv()
    
    correo_emisor = os.getenv('EMAIL_HOST_USER')
    password = os.getenv('EMAIL_HOST_PASSWORD')
    correo_destino = correo.strip().lower()
    codigo = generadorCodigo()

    try:

        conexion = redis.Redis(
            host = "localhost",
            port = 6379,
            decode_responses=True,
            socket_connect_timeout=5,
            socket_timeout=5,
        )

        clave = f"codigoDeVerificacion:{correo_destino}"
        limitadorEmail =limitadorDeUso(conexion,f"limiteEmail:{correo_destino}", 3600)

        if isinstance(limitadorEmail, JsonResponse):
            return limitadorEmail
        elif not limitadorEmail:
            return JsonResponse({'error': 'Demasiados intentos. Espera unos minutos.'}, status=429)
        
        conexion.set(clave, str(codigo), ex=1200)

    except redis.exceptions.RedisError:
        logger.exception("error de redis")

        return JsonResponse({
              'error': 'hubo un error en servidor. Intenta más tarde '
          }, status = 503)

    text = f"""Tu código de 6 dígitos es: {codigo}.\n\nUsa este código para verficar que {correo_destino} si existe.\n\n\
            Ingresa este código únicamente en una aplicación o sitio web oficial. Nunca lo compartas con nadie. 
            Si lo haces, es posible que otras personas obtengan acceso no autorizado
            a tu cuenta"""

    html = f"""
            <html>
                <body>
                    <table width="100%" cellpadding="0" cellspacing="0">
                        <tr>
                            <td>
                                <h1>¡Ya estas cerca!</h1>
                                <p>confirma tu cuenta poniendo este codigo</p>
                            </td>
                        </tr>
    
    
                        <tr>
                            <td>
                                < style = "
                            border-radius:8%;
                            border: transparente;
                            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
                            padding: 0.8rem;"
                                input type="text" value={codigo} readonly/>
                            </td>
                        </tr>
    
                        <tr>
                            <td>
                                <p>Si alguien solicita este código no compartas este códigocon nadie. Es posible que esten intentando hackear tu cuenta.</p>
                            </td>
                        </tr>
                    </table>
                    <h5>Logiquic</h5>
                </body>
            </html>"""
     
    mensaje = MIMEMultipart("alternative")
        
    mensaje.attach(MIMEText(text, 'plain', 'utf-8'))
    mensaje.attach(MIMEText(html, 'html', 'utf-8'))

    mensaje["Subject"] = "Verificación de Logiquic"
    mensaje["From"] = correo_emisor
    mensaje["To"] = correo_destino

    try:
        with smtplib.SMTP_SSL(
            "smtp.gmail.com",
            465,
            timeout= 20
        )as servidor:

            servidor.login(correo_emisor, password)
            servidor.send_message(mensaje)

        return JsonResponse({
            'activaVerificacion': True
        }, status = 200)

    except smtplib.SMTPRecipientsRefused:
        
        eliminarCodigo(conexion, clave)
        return JsonResponse({
            'error': 'Correo rechazado'
        },  status = 400)

    except smtplib.SMTPAuthenticationError:

        eliminarCodigo(conexion, clave)
        logger.exception("Error de autenticación con Gmail.")
        return JsonResponse({
            'error':"hubo un problema en el servidor. Intenta mas tarde"
        }, status = 500)

    except smtplib.SMTPException:

        eliminarCodigo(conexion, clave)
        logger.exception("Error SMTP al enviar correo.")
        return JsonResponse({
            'error': "hubo un problema en el servidor. Intenta más tarde."
        }, status = 503)

def verificacionDatos(request, autenticacion):
    if request.method == "POST":
        try:
            datos = json.loads(request.body) 
            
        except  (json.JSONDecodeError, UnicodeDecodeError):

            return JsonResponse({
                'error': 'el cuerpo de la petición no es un JSON válido.'
            }, status=400)

        if not isinstance(datos, dict):
            return JsonResponse({
                'error': 'Formato de datos incorrecto.'
            }, status=400)

        email = datos.get('email')
        password = datos.get('password')

        if  not isinstance(email, str) or not isinstance(password, str):
            return JsonResponse({
                'error': 'Datos incorrectos.'
            }, status=400)

        email = email.strip()

        if not email or not password:
            return JsonResponse({
                'error': 'Debes proporcionar tus credenciales.'
            }, status=400)

        if autenticacion == 'login':
            return email, password

        else:
            usuario = datos.get('usuario')

            if not isinstance(usuario, str):
                return JsonResponse({
                    'error': 'Debes proporcionar tus credenciales.'
                }, status=400)

            usuario = usuario.strip()

            if 10 <= len(password) <= 68:
                return usuario, email, password

            else:
        
                return JsonResponse({
                    'error': 'Datos de registro incorrectos.'
                }, status=400)


    else:
        return JsonResponse({
            'error': 'método no permitido. Usa POST.'
        }, status=405)