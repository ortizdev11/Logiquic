from django.db import transaction
from celery import shared_task
import requests
from google.genai.errors import ServerError
import logging
import json
from ..models import Problemas 
from ..judge0 import ejecutarCodigo
from .clienteApi import cliente
from .prompts import enviarMesanjeIA

#aqui se valida los ejercicios generados por Gemini,  guardar los ejercicios en la base de datos y coordinar la tarea de Celery.

#se crea el logging para saber que error paso

logger = logging.getLogger(__name__)
@transaction.atomic
def guardar_ejercicios(ejercicios):
    
    if len(ejercicios) != 9:
        raise ValueError("Se necesitan exactamente 9 ejercicios")
    
    objetos = []

    for ejercicio in ejercicios:
        objetos.append(
            Problemas(
                dificultad=ejercicio["dificultad"].lower(),
                contenido={
                    "titulo": ejercicio["titulo"].strip(),
                    "concepto": ejercicio["concepto"].strip(),
                    "descripcion": ejercicio["descripcion"].strip(),
                    "restricciones": ejercicio["restricciones"].strip(),
                },
                referenciaPython=ejercicio["solucionReferenciaPython"],
                salidaTerminal=ejercicio["casos_prueba"]
            )
        )

    Problemas.objects.bulk_create(objetos) #esto guarda las cosas en las base de datos pero en objectos en vez de save que guarda por ejercicios pero ojo en la base de datos salem separado cada objecto
     
# Create your views here.)

def validarEjercicio(ejercicio):

    if not isinstance(ejercicio, dict):
        raise ValueError("El ejercicio debe ser un objeto")

    codigo = ejercicio.get("solucionReferenciaPython")
    casos = ejercicio.get("casos_prueba")

    if not isinstance(codigo, str) or not codigo.strip():
        raise ValueError("La solución Python no es válida")

    if not isinstance(casos, list) or len(casos) < 5:
        raise ValueError("El ejercicio necesita al menos 5 casos de prueba")

    for caso in casos:
        if not isinstance(caso, dict):
            raise ValueError("Caso de prueba inválido")

        if not isinstance(caso.get("entrada"), str):
            raise ValueError("La entrada debe ser un string")

        if not isinstance(caso.get("salida_esperada"), str):
            raise ValueError("La salida esperada debe ser un string")

        entrada = caso["entrada"]
        salidaEsperada = caso["salida_esperada"]

        respuesta = ejecutarCodigo(codigo, 71, entrada)

        estado = respuesta.get("status", {})

        logger.debug("Código: %s", codigo)
        logger.debug("Entrada: %r", entrada)
        logger.debug("Respuesta Judge0: %s", respuesta)

        if estado.get("id") != 3:
            logger.error(
                "Error ejecutando solución: %s",
                estado.get("description"),
                respuesta.get("stderr")
            )
            return False

        salidaObtenida = respuesta.get("stdout") or ""

        if salidaObtenida.rstrip("\r\n") != salidaEsperada.rstrip("\r\n"):
            logger.error(
                "Resultado incorrecto. Esperado: %r | Obtenido: %r",
                salidaEsperada,
                salidaObtenida
            )
            return False

    return True
@shared_task(
        autoretry_for = (
            ServerError,
            ValueError,   # incluye JSONDecodeError
            requests.exceptions.Timeout,
            requests.exceptions.ConnectionError,
        ), # si función lanza una excepción, Celery puede programar otro intento.
        retry_backoff = 60, #espera 60s. luego 120s etc
        retry_kwargs = {'max_retries': 3} # establece un maximo de 3 reintentos automaticos
)

def creadorDeProblemas():

    facil, medio, dificil = 0, 0, 0

    if cliente is None:
        raise RuntimeError("no existe el cliente de gemini")
        
    try:
        peticionIa = enviarMesanjeIA()
        datos = json.loads(peticionIa.text)

        if not isinstance(datos, dict):
            raise ValueError("La respuesta de Gemini debe ser un objeto JSON")

        ejercicios = datos.get("ejercicios")

        if not isinstance(ejercicios, list):
             raise ValueError("ejercicios no es un array")
             
        if len(ejercicios) != 9:
            raise ValueError("se esperaban 9 ejercicios")


        for ejercicio in datos["ejercicios"]:
                if ejercicio.get("titulo") == "Agrupamiento de Anagramas":
                    logger.warning(
                        "EJERCICIO COMPLETO:\n%s",
                        json.dumps(ejercicio, indent=4, ensure_ascii=False)
                    )

        for ejercicio in ejercicios:

            if not isinstance(ejercicio, dict):
                raise ValueError("Cada ejercicio debe ser un objeto")
            
            dificultad = ejercicio.get("dificultad")

            if not isinstance(dificultad, str):
                raise ValueError("Dificultad inválida")

            dificultad = dificultad.lower().strip()
            ejercicio['dificultad'] = dificultad

            if dificultad == "fácil":
                facil += 1
            elif dificultad == "medio":
                medio += 1
            elif dificultad == "difícil":
                dificil += 1
            else:
                raise ValueError("Dificultad no reconocida")

            titulo = ejercicio.get('titulo')
            concepto = ejercicio.get('concepto')
            descripcion = ejercicio.get('descripcion')
            solucionReferenciaPython = ejercicio.get('solucionReferenciaPython')
            restricciones = ejercicio.get("restricciones")

            if not isinstance(titulo, str) or not isinstance(concepto, str) or not isinstance(descripcion, str) or not isinstance(solucionReferenciaPython, str) or not isinstance(restricciones, str):
                raise ValueError("se espera que cada clave sea un string")

            if titulo.strip() == "" or concepto.strip() == "" or descripcion.strip() == "" or solucionReferenciaPython.strip() == "" or restricciones.strip() == "":
                raise ValueError("se espera que cada clave tengo su string bien argumentado")

            ejercicio["titulo"] = titulo.strip()
            ejercicio["concepto"] = concepto.strip()
            ejercicio["descripcion"] = descripcion.strip()
            ejercicio["solucionReferenciaPython"] = solucionReferenciaPython.strip()
            ejercicio["restricciones"] = restricciones.strip()

            validacionEjercicios = validarEjercicio(ejercicio)

            if not validacionEjercicios:
               raise ValueError(f"La solución no superó las pruebas: {ejercicio['titulo']}")

        if facil == 3 and medio == 3 and dificil == 3:
                guardar_ejercicios(ejercicios)
                logger.info("se guardo los problemas con exito")
                return
        else:
            raise ValueError("no se crearon bien los tras ejercicios por dificultad")

    except json.JSONDecodeError as error:
        logger.error(error)
        raise 
        
    except Exception:
        logger.exception("Error durante la generación o guardado de ejercicios")
        raise