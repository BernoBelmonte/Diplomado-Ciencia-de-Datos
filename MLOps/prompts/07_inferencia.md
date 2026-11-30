Crea el archivo `src/predecir.py` para realizar predicciones utilizando un modelo almacenado en MLflow Model Registry.

El proyecto ya contiene el modelo registrado `Calidad_Vino_Modelo`, con versiones y el alias `champion`.

## 1. Configuración de MLflow

- Utilizar `mlflow.set_tracking_uri("sqlite:///mlflow.db")`.
- Utilizar `MlflowClient` para consultar el modelo registrado.
- Mantener el entorno Python existente.
- No crear experimentos ni ejecuciones nuevas.

## 2. Consultar el modelo

- Utilizar `client.get_model_version_by_alias()` para consultar la versión con alias `champion`.
- Mostrar el nombre del modelo registrado y el número de versión seleccionado.
- Informar claramente si el alias no existe.

## 3. Cargar el modelo

- Utilizar `mlflow.sklearn.load_model()`.
- Cargar mediante la URI `models:/Calidad_Vino_Modelo@champion`.
- No utilizar rutas directas a archivos `.pkl` o `.skops`.
- No volver a entrenar el modelo.

## 4. Datos de predicción

- Crear un DataFrame de pandas con un registro de ejemplo del dataset de calidad del vino.
- Incluir las 11 variables predictoras originales.
- Conservar los nombres y el orden de las columnas utilizados durante el entrenamiento.
- No incluir la columna `quality` en los datos de entrada.

## 5. Realizar la predicción

- Utilizar `modelo.predict()` sobre el DataFrame.
- Mostrar en la terminal las características del vino y la calidad estimada.
- No modificar ni sobrescribir el modelo registrado.

## 6. Restricciones

- No modificar `src/entrenar.py`.
- No modificar `src/comparar_modelos.py`.
- No modificar `src/registrar_modelo.py`.
- No modificar el notebook original.
- No utilizar FastAPI, Flask ni servidores REST.
- No incorporar Docker ni PostgreSQL.
- No crear nuevas clases.
- No instalar dependencias adicionales sin autorización.
- Mantener el código organizado mediante funciones sencillas.

## Resultado esperado

Al ejecutar:

`python -m src.predecir`

El programa debe consultar el alias `champion`, cargar el modelo registrado y realizar una predicción sin volver a entrenarlo.

Al finalizar, explicar brevemente cómo modificar el alias `champion` permite cambiar el modelo utilizado en futuras ejecuciones.