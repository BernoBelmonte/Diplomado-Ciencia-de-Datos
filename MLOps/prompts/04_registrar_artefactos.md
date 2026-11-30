Lee el archivo `src/03_entrenar_experimentos.py` y crea `src/04_entrenar_artefactos.py` para incorporar el registro de artefactos y del modelo entrenado utilizando MLflow.

El proyecto ya implementa MLflow Tracking con SQLite y registra los hiperparámetros y las métricas del modelo RandomForestRegressor.

## Requisitos

### 1. Mantener las funcionalidades existentes

- Conservar el entrenamiento con RandomForestRegressor.
- Mantener los parámetros configurables mediante argparse.
- Mantener las métricas MAE, RMSE y R2.
- Mantener `mlflow.set_tracking_uri("sqlite:///mlflow.db")`.
- No modificar el notebook original.

### 2. Configurar el experimento

- Utilizar un nuevo experimento llamado `Calidad_Vino_Artefactos`.
- Crear el experimento si no existe.
- Establecer como ubicación de artefactos la carpeta `artifacts/` de la raíz del proyecto.
- Utilizar `pathlib` para generar una URI absoluta de la carpeta.
- Si el experimento ya existe, reutilizarlo y comprobar que su ubicación de artefactos corresponde a la carpeta configurada.
- No eliminar ni modificar los experimentos anteriores.
- No utilizar `mlruns` como ubicación de artefactos.

### 3. Registrar un archivo CSV

- Generar `resultados/predicciones.csv`.
- Incluir las columnas `real` y `prediccion`.
- Registrar el CSV mediante `mlflow.log_artifact()`.

### 4. Registrar una gráfica

- Generar `resultados/comparacion.png`.
- Mostrar los valores reales frente a los valores predichos.
- Utilizar matplotlib.
- Registrar la gráfica mediante `mlflow.log_artifact()`.
- Cerrar la figura después de guardarla.

### 5. Registrar el modelo entrenado

- Utilizar `mlflow.sklearn.log_model()`.
- Registrar el RandomForestRegressor entrenado con el nombre `modelo_random_forest`.
- Utilizar el argumento `name` compatible con MLflow 3.
- Mostrar la URI del modelo registrado.
- No utilizar Model Registry ni asignar versiones o alias.

### 6. Mostrar los resultados

Al finalizar cada ejecución, mostrar en la terminal:

- Identificador de la ejecución.
- MAE, RMSE y R2.
- Ubicación de los artefactos.
- URI del modelo registrado.

## Restricciones

- Mantener el proyecto sencillo.
- No incorporar Docker ni PostgreSQL.
- No utilizar servidores remotos.
- No utilizar autologging.
- No incorporar nuevas clases.
- No modificar el dataset ni el algoritmo.
- Conservar la estructura de funciones existente.
- Ejecutar el programa desde la raíz del proyecto.

## Resultado esperado

Al ejecutar `python -m src.entrenar`, se debe registrar una nueva ejecución en MLflow con sus parámetros, métricas, archivos CSV, gráfica PNG y modelo entrenado.

La base SQLite debe permanecer en `mlflow.db`, mientras que los archivos y modelos deben almacenarse utilizando la ubicación `artifacts/` configurada para el experimento.

Explicar brevemente los cambios realizados y cómo consultar los resultados desde MLflow UI.