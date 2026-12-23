import json
import os
from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase

EMAIL = "rtzbrnr@gmail.com"
USUARIO = "rtzbrnr"
PASSWORD = "ClaveSegura123"


class RedisFalso:
    """Imita lo mínimo de Redis, guardando todo en un diccionario."""

    def __init__(self):
        self.datos = {}

    def set(self, clave, valor, ex=None, nx=False):
        if nx and clave in self.datos:
            return None
        self.datos[clave] = str(valor)
        return True

    def get(self, clave):
        return self.datos.get(clave)

    def decr(self, clave):
        nuevo = int(self.datos.get(clave, 0)) - 1
        self.datos[clave] = str(nuevo)
        return nuevo

    def delete(self, clave):
        self.datos.pop(clave, None)


class PruebaRegistroCompleto(TestCase):

    def setUp(self):
        self.redis_falso = RedisFalso()

        # Cada vez que el código haga redis.Redis(...), recibe el falso
        parche_redis = patch("redis.Redis", side_effect=lambda *a, **k: self.redis_falso)
        parche_redis.start()
        self.addCleanup(parche_redis.stop)

        # Gmail falso: no se envía nada de verdad
        parche_smtp = patch("smtplib.SMTP_SSL")
        self.smtp_falso = parche_smtp.start()
        self.addCleanup(parche_smtp.stop)

        # Variables de entorno falsas para el remitente
        parche_env = patch.dict(os.environ, {
            "EMAIL_HOST_USER": "prueba@test.com",
            "EMAIL_HOST_PASSWORD": "no-importa",
        })
        parche_env.start()
        self.addCleanup(parche_env.stop)

    # ---------- funciones de ayuda ----------

    def enviar(self, ruta, datos):
        return self.client.post(
            ruta,
            data=json.dumps(datos),
            content_type="application/json",
        )

    def registrar(self, usuario=USUARIO, email=EMAIL, password=PASSWORD):
        return self.enviar("/registro/", {
            "usuario": usuario,
            "email": email,
            "password": password,
        })

    def codigo_guardado(self, email=EMAIL):
        return self.redis_falso.get(f"codigoDeVerificacion:{email}")

    # ---------- el flujo completo ----------

    def test_flujo_completo_crea_la_cuenta(self):
        # 1. Registro: pide el código
        respuesta = self.registrar()
        self.assertEqual(respuesta.status_code, 200)
        self.assertTrue(respuesta.json().get("verificacion"))

        # 2. Todavía NO debe existir el usuario
        self.assertFalse(User.objects.filter(email=EMAIL).exists())

        # 3. Se guardaron los datos pendientes y el código en Redis
        self.assertIsNotNone(self.redis_falso.get(f"usuario:{EMAIL}"))
        codigo = self.codigo_guardado()
        self.assertIsNotNone(codigo)
        self.assertEqual(len(codigo), 6)

        # 4. Se "envió" un correo
        servidor = self.smtp_falso.return_value.__enter__.return_value
        servidor.send_message.assert_called_once()

        # 5. Código incorrecto: no se crea la cuenta
        mal = self.enviar("/verificar-codigo/", {"email": EMAIL, "codigo": "000000"})
        self.assertEqual(mal.status_code, 400)
        self.assertFalse(User.objects.filter(email=EMAIL).exists())

        # 6. Código correcto: se crea la cuenta
        bien = self.enviar("/verificar-codigo/", {"email": EMAIL, "codigo": codigo})
        self.assertEqual(bien.status_code, 201)

        datos = bien.json()
        self.assertTrue(datos["cuentaVerificada"])
        self.assertIn("acceso", datos)
        self.assertEqual(datos["email"], EMAIL)

        # 7. El usuario existe y la contraseña quedó cifrada
        usuario = User.objects.get(email=EMAIL)
        self.assertEqual(usuario.username, USUARIO)
        self.assertNotEqual(usuario.password, PASSWORD)
        self.assertTrue(usuario.check_password(PASSWORD))

        # 8. Llegó la cookie del refresh token
        self.assertIn("Refresh_Token", bien.cookies)
        self.assertTrue(bien.cookies["Refresh_Token"]["httponly"])

        # 9. Se limpió Redis
        self.assertIsNone(self.codigo_guardado())

    def test_registro_sin_usuario_genera_nombre_aleatorio(self):
        respuesta = self.registrar(usuario="")
        self.assertEqual(respuesta.status_code, 200)
        self.assertTrue(respuesta.json().get("verificacion"))

        codigo = self.codigo_guardado()
        bien = self.enviar("/verificar-codigo/", {"email": EMAIL, "codigo": codigo})
        self.assertEqual(bien.status_code, 201)

        usuario = User.objects.get(email=EMAIL)
        self.assertEqual(len(usuario.username), 9)

    # ---------- casos que deben fallar ----------

    def test_registro_rechaza_get(self):
        respuesta = self.client.get("/registro/")
        self.assertEqual(respuesta.status_code, 405)

    def test_registro_rechaza_password_corta(self):
        respuesta = self.registrar(password="corta")
        self.assertEqual(respuesta.status_code, 400)

    def test_registro_rechaza_email_vacio(self):
        respuesta = self.registrar(email="")
        self.assertEqual(respuesta.status_code, 400)

    def test_registro_rechaza_email_ya_existente(self):
        User.objects.create_user(username="otro", email=EMAIL, password=PASSWORD)
        respuesta = self.registrar()
        self.assertEqual(respuesta.status_code, 400)

    def test_registro_rechaza_usuario_ya_existente(self):
        User.objects.create_user(username=USUARIO, email="otro@gmail.com", password=PASSWORD)
        respuesta = self.registrar()
        self.assertEqual(respuesta.status_code, 400)

    def test_verificar_sin_haber_registrado(self):
        respuesta = self.enviar("/verificar-codigo/", {"email": EMAIL, "codigo": "123456"})
        self.assertEqual(respuesta.status_code, 400)
        self.assertFalse(User.objects.filter(email=EMAIL).exists())

    def test_verificar_bloquea_despues_de_5_intentos(self):
        self.registrar()
        for _ in range(5):
            self.enviar("/verificar-codigo/", {"email": EMAIL, "codigo": "000000"})

        sexto = self.enviar("/verificar-codigo/", {"email": EMAIL, "codigo": "000000"})
        self.assertEqual(sexto.status_code, 429)