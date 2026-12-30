import base64
import requests
import logging

logger = logging.getLogger(__name__)

def ejecutarCodigo(codigo, idLenguaje, entrada):
    url = "https://ce.judge0.com/submissions?base64_encoded=true&wait=true"

    # Codificar el código fuente en UTF-8 y después en Base64
    codigoEncoded = base64.b64encode(
        codigo.encode("utf-8")
    ).decode("ascii")

    # Codificar la entrada en UTF-8 y después en Base64
    entradaEncoded = base64.b64encode(
        entrada.encode("utf-8")
    ).decode("ascii")

    datos = {
        "source_code": codigoEncoded,
        "language_id": idLenguaje,
        "stdin": entradaEncoded,
    }

    respuesta = requests.post(
        url,
        json=datos,
        headers={
            "Content-Type": "application/json; charset=utf-8"
        },
        timeout=30
    )

    if not respuesta.ok:
        logger.error(
            "Error Judge0 | HTTP: %s | Respuesta: %s",
            respuesta.status_code,
            respuesta.text
        )

    respuesta.raise_for_status()

    resultado = respuesta.json()

    # Decodificar los campos de texto que Judge0 devuelve en Base64
    for campo in ("stdout", "stderr", "compile_output", "message"):
        valor = resultado.get(campo)

        if valor is not None:
            resultado[campo] = base64.b64decode(
                valor
            ).decode("utf-8")

    return resultado
