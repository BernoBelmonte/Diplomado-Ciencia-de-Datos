# CLAUDE.md — Proyecto Calidad del Vino

## Objetivo

Desarrollar una practica MLOps utilizando Python, scikit-learn y MLflow.

## Entorno Python

El proyecto utiliza un entorno UV existente.

Ruta del intérprete:

`/home/ber/Documents/Projects/DataProjects/MLOps/.venv/bin/python`

## Reglas generales

- Utilizar Python 3.
- Utilizar exclusivamente el intérprete Python indicado.
- Mantener un código sencillo, legible y modular.
- Utilizar scikit-learn para entrenar los modelos.
- Utilizar MLflow para registrar los experimentos.
- No incorporar Docker, FastAPI ni bases de datos.
- No utilizar clases cuando las funciones sean suficientes.
- Mantener las variables y funciones en español.
- Utilizar comentarios técnicos breves cuando sean necesarios.
- Conservar el algoritmo RandomForestRegressor del notebook original.
- Mantener random_state=42 para facilitar la reproducibilidad.

## Organización

- notebooks/: notebooks originales.
- src/: código Python del entrenamiento.
- data/: archivos de datos descargados.
- models/: modelos guardados localmente.
- prompts/: instrucciones para el agente.

## Restricciones

- No modificar el notebook original.
- No cambiar el algoritmo sin autorización.
- No incorporar dependencias innecesarias.
- No generar archivos adicionales sin necesidad.
- No incorporar Docker, PostgreSQL, APIs ni servidores adicionales.

## Criterios de calidad

- El entrenamiento debe ejecutarse desde la terminal.
- Las métricas deben mostrarse claramente.
- Los experimentos deben poder compararse en MLflow.
- Los scripts deben funcionar desde la raíz del proyecto.

## Almacenamiento

- Utilizar SQLite local mediante mlflow.set_tracking_uri("sqlite:///mlflow.db").
- Mantener la base de datos mlflow.db en la raíz del proyecto.
- No configurar servidores de tracking externos.
- No utilizar variables de entorno para configurar MLflow.

## Estándar de documentación Python

Todos los archivos Python generados o modificados deben seguir
el estándar de documentación de la skill
`.agents/skills/python-documentation/SKILL.md`.

Reglas obligatorias:

- Documentar las funciones relevantes mediante docstrings.
- Explicar los bloques de código cuya finalidad no sea evidente.
- Utilizar comentarios profesionales en español.
- Explicar decisiones técnicas y supuestos importantes.
- Evitar comentarios redundantes.
- Mantener el funcionamiento y la estructura existentes.

Consultar la skill antes de generar o modificar código Python.