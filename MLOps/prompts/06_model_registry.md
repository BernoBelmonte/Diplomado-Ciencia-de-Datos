Crea el archivo `src/registrar_modelo.py` para registrar y administrar versiones de modelos utilizando MLflow Model Registry.

El proyecto ya tiene modelos entrenados y almacenados en MLflow 3 como resultado `Comparacion_Modelos_Vino`.

## 1. Configuración

- Mantener `mlflow.set_tracking_uri("sqlite:///mlflow.db")`.
- Utilizar MLflow 3.
- Utilizar `MlflowClient` para administrar versiones y alias.
- No modificar los experimentos anteriores.
- No volver a entrenar los modelos.
- No crear nuevas bases de datos ni cambiar las carpetas de artefactos.

## 2. Registrar un modelo existente

- Utilizar el nombre de modelo registrado `Calidad_Vino_Modelo`.
- Recibir mediante argparse el argumento obligatorio `--model_id`.
- Construir la URI `models:/<model_id>` del modelo previamente almacenado.
- Comprobar que el modelo existe antes de registrarlo.
- Registrar el modelo mediante `mlflow.register_model()`.
- Crear automáticamente el Registered Model si todavía no existe.
- Si ya existe, crear una nueva versión.
- Mostrar el nombre del modelo registrado y el número de versión generado.
- No registrar automáticamente los tres modelos de la práctica anterior.

## 3. Administración de versiones

- Implementar una opción `--listar` que permita consultar todas las versiones de `Calidad_Vino_Modelo`.
- Mostrar el número de versión, la URI de origen y los alias asignados.
- Utilizar las funciones de `MlflowClient`.
- No eliminar versiones existentes.

## 4. Asignar alias

- Implementar una opción `--champion VERSION`.
- Utilizar `client.set_registered_model_alias()` para asignar el alias `champion` a la versión indicada.
- Comprobar que la versión existe antes de asignar el alias.
- Permitir cambiar el alias a otra versión cuando el usuario lo solicite.
- No seleccionar automáticamente un modelo por sus métricas.

## 5. Consultar el modelo seleccionado

- Implementar una opción `--consultar_champion`.
- Utilizar `client.get_model_version_by_alias()` para recuperar la versión identificada como `champion`.
- Mostrar el nombre del modelo, número de versión y URI `models:/Calidad_Vino_Modelo@champion`.
- Informar claramente si todavía no existe el alias.

## 6. Restricciones

- No modificar `src/entrenar.py`.
- No modificar `src/comparar_modelos.py`.
- No modificar el notebook original.
- No utilizar Model Stages como Staging, Production o Archived.
- No utilizar autologging.
- No incorporar Docker, PostgreSQL ni servidores remotos.
- No crear clases innecesarias.
- Mantener el código organizado mediante funciones sencillas.
- Utilizar únicamente las dependencias existentes.
- No realizar registros duplicados automáticamente al consultar o listar versiones.

## Resultado esperado

El script debe permitir:

1. Registrar un modelo previamente almacenado en MLflow.
2. Crear nuevas versiones del modelo registrado.
3. Listar las versiones disponibles.
4. Asignar el alias champion a una versión.
5. Consultar qué versión tiene actualmente el alias champion.

Mostrar mensajes claros en la terminal y explicar brevemente cómo utilizar cada comando.