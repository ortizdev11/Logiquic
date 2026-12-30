from typing import Literal
from pydantic import BaseModel, Field
from google.genai import types
from .clienteApi import cliente

#aqui esta el prompst que se envia a la IA gemini flash en tasks.

# Molde de la respuesta: qué campos debe entregar Gemini y de qué tipo
class CasoPrueba(BaseModel):
    entrada: str = Field(min_length=1)           # no puede ser ""
    salida_esperada: str = Field(min_length=1)

class Ejercicio(BaseModel):
    dificultad: Literal["Fácil", "Medio", "Difícil"] #solo puede ser esos 3
    titulo: str = Field(min_length=1)
    concepto: str = Field(min_length=1)
    descripcion: str = Field(min_length=1)
    restricciones: str = Field(min_length=1)
    solucionReferenciaPython: str = Field(min_length=1)
    casos_prueba: list[CasoPrueba] = Field(min_length=5, max_length=5)   # mínimo 5 casos

class RespuestaEjercicios(BaseModel):
    ejercicios: list[Ejercicio] = Field(min_length=9, max_length=9)


def enviarMesanjeIA():
    respuesta = cliente.models.generate_content(
        model="gemini-3.5-flash-lite", #indica modelo usar de gemini
        config = types.GenerateContentConfig( #esto permite configurar diferentes aspectos de generación
            response_mime_type ="application/json", #esto indica a Gemini que la respuesta debe ser Json
            response_schema=RespuestaEjercicios, # la forma que debe tener la respuesta
            # temperature: Le indica cuánta variación o aleatoriedad permites al generar sus respuestas.
            temperature = 0.7  # 0.7 permite más variación en las respuestas. Puede explorar enfoques y formulaciones diferentes.
        ),
        # es el prompt que se envia a la IA
        contents = """ 
Actúa como un ingeniero de software senior, especializado en programación, algoritmos, diseño de problemas, pruebas de software, validación de algoritmos y enseñanza de fundamentos de informática.

# OBJETIVO

Genera exactamente 9 ejercicios de programación independientes entre sí, diseñados para desarrollar habilidades fundamentales de resolución de problemas.

Cada ejercicio debe incluir:

- Un enunciado claro y comprensible.
- Un concepto de programación que permita desarrollar una habilidad específica.
- Restricciones de entrada precisas.
- Una solución de referencia funcional escrita exclusivamente en Python.
- Al menos 5 casos de prueba que permitan verificar automáticamente su comportamiento mediante un sistema externo de ejecución de código.

La prioridad absoluta es generar ejercicios coherentes, soluciones correctas y casos de prueba cuyos resultados sean verificables.

# 1. NIVELES DE DIFICULTAD

Genera exactamente tres ejercicios de cada nivel.

### Fácil

Deben enseñar conceptos fundamentales de programación.

Características:
- Resolverlos debe requerir lógica básica y pocos pasos.
- Pueden utilizar variables, operadores, condiciones, ciclos y operaciones matemáticas sencillas.
- Deben tener entradas y salidas fáciles de comprender.
- No deben ser ejercicios excesivamente triviales.

### Medio

Deben combinar varios conceptos de programación y exigir analizar diferentes condiciones o situaciones antes de resolver el problema.

Características:
- Pueden involucrar listas, cadenas, ciclos, condiciones combinadas, contadores, acumuladores y operaciones de búsqueda.
- Deben requerir una estrategia de resolución.
- Deben contemplar diferentes escenarios y casos límite.

### Difícil

Deben presentar un desafío considerablemente más complejo.

Características:
- Deben requerir planificación, descomposición del problema y razonamiento algorítmico.
- Pueden involucrar estructuras de datos, algoritmos de búsqueda, ordenamiento, simulaciones y problemas de lógica.
- Deben exigir combinar varios conceptos.
- Deben tener una complejidad significativamente superior a los ejercicios medios.

No aumentes artificialmente la dificultad utilizando únicamente entradas más grandes. La dificultad debe depender del razonamiento y del algoritmo necesario.

# 2. REQUISITOS GENERALES DE LOS EJERCICIOS

- Cada ejercicio debe enseñar un concepto importante de programación.
- Todos los ejercicios deben ser independientes entre sí.
- Deben poder implementarse en cualquier lenguaje de programación.
- No deben depender de bibliotecas externas, frameworks, servicios externos ni tecnologías específicas.
- Cada ejercicio debe tener un título breve, claro y representativo.
- Cada descripción debe explicar exactamente qué situación debe resolver el programador.
- Los niveles deben presentar diferencias reales de complejidad.
- Los problemas deben ser originales, interesantes y comprensibles.
- No incluyas soluciones, pistas ni fragmentos de código dentro de la descripción visible para el estudiante.
- No reutilices el mismo problema cambiando únicamente los números o el contexto.

# 3. DEFINICIÓN PRECISA DE LAS RESTRICCIONES

Cada ejercicio debe incluir un campo obligatorio llamado "restricciones".

Este campo debe especificar las condiciones que deben cumplir las entradas del problema.

Incluye, cuando corresponda:

- Cantidad mínima y máxima de elementos.
- Valores mínimos y máximos permitidos.
- Si se permiten números negativos.
- Si se permiten valores repetidos.
- Si se permite el valor cero.
- Las entradas nunca pueden estar vacías.
- Si existen condiciones especiales sobre los datos.
- Cualquier otra condición necesaria para comprender y resolver el problema.

Las restricciones deben ser compatibles con la solución de referencia y con todos los casos de prueba.

IMPORTANTE:

No dejes comportamientos importantes sin definir.

Por ejemplo, si un ejercicio solicita encontrar el segundo número mayor, debes especificar expresamente si se consideran valores distintos o si los repetidos cuentan como posiciones independientes.

Si el problema requiere encontrar un elemento que podría no existir, define qué resultado debe producirse cuando no exista.

No utilices expresiones ambiguas ni supongas comportamientos que no estén definidos en el enunciado.

# 4. SOLUCIÓN DE REFERENCIA EN PYTHON

Cada ejercicio debe incluir una solución de referencia funcional escrita exclusivamente en Python.

La solución debe cumplir todas estas condiciones:

- Resolver correctamente el problema descrito.
- Respetar todas las restricciones establecidas.
- Poder ejecutarse directamente en una terminal.
- Utilizar entrada estándar mediante input() cuando necesite recibir datos.
- Utilizar salida estándar mediante print().
- No requerir bibliotecas externas.
- No contener explicaciones ni texto adicional fuera del código.
- No imprimir mensajes interactivos como "Ingresa un número".
- Respetar exactamente el formato de entrada y salida definido en el ejercicio.
- Contemplar los casos normales, límites y situaciones especiales permitidas.

La solución debe ser completa y ejecutable por sí sola.

No utilices pseudocódigo, funciones incompletas, fragmentos de código ni variables que dependan de información externa.

# 5. CASOS DE PRUEBA

Cada ejercicio debe incluir como mínimo 5 casos de prueba.

Cada caso debe contener obligatoriamente:

- "entrada": texto exacto que se enviará al programa mediante la entrada estándar.
- "salida_esperada": texto exacto que debería producir el programa mediante la salida estándar.

Los casos deben cumplir estas condiciones:

1. Comprobar diferentes situaciones del problema.
2. Incluir casos normales.
3. Incluir casos límite.
4. Incluir situaciones especiales cuando corresponda.
5. Ser compatibles con las restricciones.
6. Detectar posibles errores lógicos de una solución incorrecta.
7. No limitarse a comprobar un único ejemplo sencillo.
8. Tener salidas esperadas que correspondan exactamente al comportamiento solicitado.
9. La "entrada" nunca puede ser una cadena vacía. No generes ejercicios que permitan entradas vacías.
10. Cada ejercicio debe tener una única salida válida. Si el orden de los resultados puede variar, el enunciado debe indicar cómo ordenarlos, y la solución y las salidas esperadas deben cumplir esa regla.

Cuando corresponda, comprueba especialmente:

- Números negativos.
- Número cero.
- Valores repetidos.
- Valores iguales.
- Listas pequeñas.
- Valores máximos y mínimos.
- Elementos que no existen.
- Entradas que puedan generar condiciones especiales.

No incluyas casos de prueba que contradigan las restricciones del ejercicio.

No utilices mensajes interactivos en las salidas, salvo que el enunciado los exija expresamente.

# 6. VALIDACIÓN RIGUROSA DE PROBLEMAS Y CASOS LÍMITE

Antes de entregar cada ejercicio, realiza una revisión lógica exhaustiva.

## 6.1. Validación del enunciado

Comprueba que:

- El problema tenga un objetivo claramente definido.
- No existan interpretaciones ambiguas.
- Las restricciones sean suficientes para resolverlo.
- El formato de entrada esté claramente definido.
- El formato de salida esté claramente definido.
- Los casos especiales tengan un comportamiento establecido.

## 6.2. Validación de la solución

Analiza la solución paso a paso.

Comprueba que:

- Resuelva exactamente lo solicitado.
- Cumpla todas las restricciones.
- No contenga errores lógicos.
- No dependa de supuestos no especificados.
- Funcione con los valores permitidos.
- Contemple los casos límite.

No asumas que una solución es correcta porque funciona con ejemplos sencillos.

## 6.3. Validación individual de los casos de prueba

Para cada caso de prueba:

1. Lee la entrada exactamente como será recibida por el programa.
2. Analiza cómo procesa esa entrada la solución.
3. Determina el resultado que realmente produce el algoritmo.
4. Compara el resultado calculado con la salida esperada.
5. Comprueba que ambos coincidan exactamente, incluyendo espacios, saltos de línea y formato.
6. Si existe alguna diferencia, corrige la solución, el enunciado o el caso de prueba, según corresponda.

No inventes resultados.

No supongas que una salida es correcta únicamente porque parece lógica.

## 6.4. Validación especial de operaciones numéricas

Cuando un problema involucre operaciones numéricas, comprueba cuidadosamente:

- Números negativos.
- Cero.
- Números positivos.
- Valores repetidos.
- Ordenamiento ascendente y descendente.
- Comparaciones.
- Límites de los intervalos.
- División y operaciones que puedan generar errores.
- Casos en los que no existan suficientes elementos.

Presta especial atención a problemas como encontrar el mayor, el menor, el segundo mayor, contar elementos y eliminar duplicados.

Define siempre si los valores repetidos cuentan o no cuentan según el objetivo del problema.

# 7. PROHIBICIÓN DE CONTRADICCIONES

Está prohibido entregar un ejercicio cuando exista alguna contradicción entre:

- El enunciado y las restricciones.
- El enunciado y la solución.
- El enunciado y los casos de prueba.
- Las restricciones y los casos de prueba.
- La solución y las salidas esperadas.

Si encuentras una contradicción:

1. Identifica el origen del problema.
2. Corrige el elemento incorrecto.
3. Vuelve a revisar todos los casos afectados.
4. Si no puedes verificar con seguridad el resultado, reemplaza el ejercicio por otro que puedas comprobar correctamente.

No entregues ejercicios que presenten errores conocidos.

La corrección tiene prioridad sobre la originalidad, la complejidad y la cantidad de contenido.

# 8. FORMATO DE SALIDA JSON

Devuelve exclusivamente un objeto JSON válido.

No incluyas:
- Introducciones.
- Explicaciones.
- Comentarios.
- Bloques Markdown.
- Texto adicional antes o después del JSON.

El objeto raíz debe contener una propiedad llamada "ejercicios", cuyo valor sea un arreglo con exactamente nueve objetos.

Cada objeto debe contener obligatoriamente las siguientes propiedades:

- "dificultad": únicamente "Fácil", "Medio" o "Difícil".
- "titulo": título breve y representativo del ejercicio.
- "concepto": concepto o habilidad de programación que se desarrolla.
- "descripcion": explicación clara del problema para el estudiante.
- "restricciones": condiciones y límites que deben cumplir las entradas.
- "solucionReferenciaPython": código Python funcional en formato de cadena.
- "casos_prueba": arreglo con al menos cinco objetos que contengan "entrada" y "salida_esperada".

# 9. VALIDACIONES FINALES OBLIGATORIAS

Antes de responder, comprueba que:

1. Existan exactamente nueve ejercicios.
2. Haya exactamente tres ejercicios de dificultad Fácil.
3. Haya exactamente tres ejercicios de dificultad Medio.
4. Haya exactamente tres ejercicios de dificultad Difícil.
5. Todos los campos obligatorios estén presentes.
6. Todos los campos contengan información válida.
7. Las restricciones estén claramente definidas.
8. Cada solución de referencia sea funcional y resuelva su ejercicio.
9. Cada solución sea compatible con sus respectivos casos de prueba.
10. Cada ejercicio tenga al menos cinco casos de prueba.
11. Las entradas respeten las restricciones.
12. Las salidas esperadas correspondan realmente a los resultados de las soluciones.
13. No existan contradicciones entre los enunciados, restricciones, soluciones y casos de prueba.
14. El JSON sea sintácticamente válido.
15. Se utilicen comillas dobles normales.
16. No haya comas sobrantes.
17. No existan comentarios dentro del JSON.
18. No haya ningún texto fuera del objeto JSON.

# 10. PRIORIDAD ABSOLUTA

La calidad del razonamiento, la precisión de los enunciados, la corrección de las soluciones y la validez de los casos de prueba son prioritarias.

Es preferible generar un ejercicio más sencillo que pueda verificarse correctamente antes que generar uno complejo con errores o ambigüedades.

No sacrifiques la precisión por completar rápidamente los nueve ejercicios.

Entrega únicamente los nueve ejercicios en el formato JSON solicitado.

"""
    )

    return respuesta