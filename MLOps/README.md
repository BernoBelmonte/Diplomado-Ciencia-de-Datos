# MLflow — Calidad del Vino

Proyecto didáctico para aprender los componentes fundamentales de **MLflow**, utilizando Python, scikit-learn, SQLite y Codex.

Se utiliza el dataset *Wine Quality* para entrenar, evaluar, comparar, almacenar y versionar modelos de Machine Learning.


## Práctica 0 — Notebook inicial

**Objetivo:** entrenar un modelo RandomForestRegressor para predecir la calidad del vino.

Abrir:

`notebooks/01_calidad_vino.ipynb`

Ejecutar las celdas para realizar:

1. Carga y exploración del dataset.
2. Separación de entrenamiento y prueba.
3. Entrenamiento del modelo.
4. Evaluación mediante MAE, RMSE y R².
5. Predicción de nuevas observaciones.

Posteriormente, utilizar Codex con el prompt:

`prompts/01_convertir_notebook.md`

El resultado será:

`src/entrenar.py`

Ejecutar:

```powershell
python -m src.01_entrenar
```

## Práctica 1 — MLflow Tracking

**Objetivo:** registrar experimentos, hiperparámetros y métricas.

Utilizar Codex con el prompt:

`prompts/02_integrar_tracking.md`

La configuración local utiliza SQLite:

```python
mlflow.set_tracking_uri("sqlite:///mlflow.db")
```

Ejecutar:

```powershell
python -m src.entrenar
```

Abrir la interfaz de MLflow:

```powershell
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

Acceder a:

http://127.0.0.1:5000

Verificar el experimento `Calidad_Vino` y sus parámetros y métricas.

### Comparar hiperparámetros

Utilizar el prompt:

`prompts/03_comparar_experimentos.md`

Ejecutar:

```powershell
python -m src.entrenar --n_estimators 50 --max_depth 5

python -m src.entrenar --n_estimators 100 --max_depth 10

python -m src.entrenar --n_estimators 200 --max_depth 15
```

Comparar MAE, RMSE y R² desde MLflow UI.

## Práctica 2 — MLflow Artifacts y Models

**Objetivo:** almacenar archivos y modelos entrenados.

Utilizar Codex con:

`prompts/04_registrar_artefactos.md`

El script debe generar y registrar:

- `predicciones.csv`: valores reales y predichos.
- `comparacion.png`: gráfica de predicciones.
- Modelo entrenado en formato MLflow.

Los artefactos se guardarán en la ubicación local `artifacts/`, configurada para el experimento `Calidad_Vino_Artefactos`.

Ejecutar:

```powershell
python -m src.entrenar
```

En MLflow UI, abrir el experimento y revisar los artefactos y el modelo registrado.


## Práctica 3 — Comparación de algoritmos

**Objetivo:** comparar diferentes algoritmos utilizando los mismos datos.

Utilizar el prompt:

`prompts/05_comparar_algoritmos.md`

Se entrenarán:

- LinearRegression
- DecisionTreeRegressor
- RandomForestRegressor

Ejecutar:

```powershell
python -m src.comparar_modelos
```

En MLflow UI, abrir el experimento:

`Comparacion_Modelos_Vino`

Comparar las métricas de los tres algoritmos y revisar el archivo:

`resultados/comparacion_modelos.csv`

La comparación inicial es exploratoria. Para seleccionar formalmente un modelo se recomienda validación cruzada y evaluación final con datos de prueba independientes.

## Práctica 4 — MLflow Model Registry

**Objetivo:** registrar versiones de modelos y administrar el alias `champion`.

Utilizar Codex con:

`prompts/06_model_registry.md`

### Registrar un modelo

Obtener su Model ID desde MLflow UI y ejecutar:

```powershell
python -m src.registrar_modelo --model_id m-abc123
```

Reemplazar `m-abc123` por el identificador real.

El modelo se registrará con el nombre:

`Calidad_Vino_Modelo`

Registrar otro modelo para crear una segunda versión:

```powershell
python -m src.registrar_modelo --model_id m-def456
```

### Listar versiones

```powershell
python -m src.registrar_modelo --listar
```

### Asignar el alias champion

Por ejemplo, seleccionar la versión 2:

```powershell
python -m src.registrar_modelo --champion 2
```

### Consultar el modelo seleccionado

```powershell
python -m src.registrar_modelo --consultar_champion
```

El modelo seleccionado podrá referenciarse utilizando:

```text
models:/Calidad_Vino_Modelo@champion
```

El alias permite cambiar la versión seleccionada sin modificar la URI utilizada por las nuevas cargas del modelo.


## Comando para visualizar los experimentos

Desde la raíz del proyecto, ejecutar:

```powershell
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

Abrir:

http://127.0.0.1:5000

Desde la interfaz se pueden consultar los experimentos, ejecuciones, métricas, parámetros, modelos y versiones registradas.

## Inferencia con MLflow Model Registry

### Realizar una predicción

Ejecutar el script de inferencia:

```powershell
python -m src.predecir
```

El programa realizará las siguientes operaciones:

1. Consultar la versión del modelo con alias `champion`.
2. Cargar el modelo mediante `mlflow.sklearn.load_model()`.
3. Utilizar las características fisicoquímicas de un vino como datos de entrada.
4. Mostrar la calidad estimada del vino.

No se realizará un nuevo entrenamiento.

### 3. Cambiar la versión del modelo

Asignar el alias `champion` a la versión 1:

```powershell
python -m src.registrar_modelo --champion 1
```

Ejecutar nuevamente:

```powershell
python -m src.predecir
```

Cambiar el alias a la versión 2:

```powershell
python -m src.registrar_modelo --champion 2
```

Volver a ejecutar:

```powershell
python -m src.predecir
```

### 4. Comparar las predicciones

Observar qué versión se utilizó y comparar los resultados obtenidos.

El script de inferencia utiliza siempre la misma URI:

```text
models:/Calidad_Vino_Modelo@champion
```

El alias permite cambiar la versión utilizada en nuevas cargas del modelo sin modificar el código Python.

## Servicio de MLFlow Model Serving

Verificar un alias champion

```powershell
python -m src.06_registrar_modelo --consultar_champion
```

Levantamos el API REST
```powershell
$env:MLFLOW_TRACKING_URI = "sqlite:///mlflow.db"
```

Iniciamos el Model Serving.
```powershell
mlflow models serve -m "models:/Calidad_Vino_Modelo@champion" -p 1234 --env-manager local
```