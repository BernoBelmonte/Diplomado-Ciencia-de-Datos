
---
name: python-documentation
description: Documenta código Python con criterios de ingeniería de software senior. Utiliza esta skill al crear, modificar, refactorizar o explicar scripts, módulos, funciones y clases Python, incorporando comentarios técnicos y docstrings claros en español.
---

# Python Documentation

## Objetivo

Generar código Python limpio, mantenible y correctamente documentado, de modo que otro desarrollador pueda comprender su propósito, funcionamiento y decisiones técnicas.

## Reglas generales

1. Escribir los comentarios y docstrings en español.
2. Utilizar un tono técnico, natural y profesional.
3. Documentar el código como lo haría un programador senior.
4. Explicar las decisiones importantes, no repetir literalmente las instrucciones.
5. Mantener comentarios breves pero suficientemente informativos.
6. No modificar el comportamiento del programa únicamente para documentarlo.
7. Aplicar estas reglas al código Python nuevo y al código existente que se modifique.

## Documentación de módulos

Al inicio de cada archivo Python, incluir un docstring que describa:

- Responsabilidad principal del módulo.
- Proceso o funcionalidad implementada.
- Dependencias o consideraciones relevantes, cuando corresponda.

## Documentación de funciones

Documentar las funciones mediante docstrings compatibles con PEP 257 y preferentemente con formato Google.

Incluir cuando corresponda:

- Descripción de la función.
- Args: parámetros y significado.
- Returns: resultado devuelto.
- Raises: excepciones relevantes.

No agregar secciones vacías ni repetir información evidente.

## Comentarios internos

Agregar comentarios para explicar:

- Decisiones de diseño o implementación.
- Transformaciones de datos importantes.
- Algoritmos o cálculos que requieran contexto.
- Validaciones y casos especiales.
- Supuestos técnicos que condicionan los resultados.
- Razones para utilizar determinados parámetros.

Evitar comentarios triviales que repitan exactamente el código.

## Estilo de documentación

Correcto:

# Se fija la semilla para reproducir la partición de entrenamiento y prueba.

Incorrecto:

# Se establece random_state en 42.

Correcto:

# El conjunto de prueba permanece separado para evaluar la generalización.

Incorrecto:

# Se divide X e y en train y test.

## Restricciones

- No incluir frases como "Este código fue generado por IA".
- No utilizar comentarios decorativos ni redundantes.
- No documentar cada línea de código.
- No inventar garantías de seguridad, rendimiento o precisión.
- No alterar nombres, contratos o lógica existente sin necesidad.
- Mantener compatibilidad con las herramientas y dependencias del proyecto.

## Verificación final

Antes de terminar:

1. Comprobar que el módulo tenga un propósito documentado.
2. Verificar que las funciones relevantes tengan docstrings.
3. Revisar que los bloques complejos contengan explicaciones útiles.
4. Eliminar comentarios obsoletos o redundantes.
5. Comprobar que el código siga siendo ejecutable.
