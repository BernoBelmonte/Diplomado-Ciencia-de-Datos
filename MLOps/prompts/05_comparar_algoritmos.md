Crea el archivo `src/comparar_modelos.py` para comparar tres algoritmos de regresión utilizando el proyecto existente de calidad del vino.

El proyecto ya cuenta con MLflow Tracking, Artifacts y Models, configurados con SQLite.

## 1. Algoritmos

Entrenar los siguientes modelos de scikit-learn:

- LinearRegression
- DecisionTreeRegressor
- RandomForestRegressor

Utilizar configuraciones sencillas y `random_state=42` en los algoritmos que lo permitan.

## 2. Preparación de datos

- Utilizar el dataset existente `data/winequality-red.csv`.
- Mantener la variable objetivo `quality`.
- Utilizar las mismas variables predictoras de la práctica anterior.
- Dividir los datos una sola vez, utilizando `train_test_split`, `test_size=0.2` y `random_state=42`.
- Utilizar exactamente los mismos datos de entrenamiento y prueba para los tres modelos.
- No modificar el dataset original.

## 3. Configuración de MLflow

- Mantener `mlflow.set_tracking_uri("sqlite:///mlflow.db")`.
- Crear o seleccionar el experimento `Comparacion_Modelos_Vino`.
- Configurar la carpeta `artifacts/` como ubicación de los artefactos al crear el experimento.
- Reutilizar el experimento si existe y comprobar su ubicación de artefactos.
- No modificar ni eliminar los experimentos anteriores.
- Ejecutar cada algoritmo dentro de su propia ejecución de MLflow mediante `mlflow.start_run()`.

## 4. Registrar los experimentos

Para cada algoritmo:

- Asignar como nombre de ejecución el nombre del algoritmo.
- Registrar el tipo de algoritmo mediante `mlflow.set_tag("algoritmo", nombre)`.
- Registrar los hiperparámetros mediante `mlflow.log_params()`.
- Calcular y registrar MAE, RMSE y R2 mediante `mlflow.log_metrics()`.
- Registrar el modelo entrenado mediante `mlflow.sklearn.log_model()` utilizando el argumento `name` compatible con MLflow 3.
- Mantener las métricas asociadas a su correspondiente ejecución.

## 5. Registrar artefactos

Para cada algoritmo:

- Crear un CSV con las columnas `real` y `prediccion`.
- Crear una gráfica de dispersión que compare valores reales y predichos.
- Guardar ambos archivos en `resultados/`, con nombres distintos para cada algoritmo.
- Registrar los archivos mediante `mlflow.log_artifact()`.
- Cerrar las figuras de matplotlib después de guardarlas.

## 6. Comparación final

Al terminar los tres entrenamientos:

- Crear una tabla con el nombre de cada algoritmo y las métricas MAE, RMSE y R2.
- Ordenar la tabla por RMSE de menor a mayor.
- Mostrar la tabla en la terminal.
- Guardar la comparación en `resultados/comparacion_modelos.csv`.
- Registrar este CSV como artefacto en una ejecución independiente llamada `Resumen_Comparacion`.
- Mostrar el algoritmo que obtuvo el menor RMSE en el conjunto de prueba, aclarando que se trata de una comparación exploratoria y no de una selección definitiva validada.

## 7. Restricciones

- No modificar `src/entrenar.py`.
- No modificar el notebook original.
- No utilizar GridSearchCV ni optimización automática.
- No incorporar Docker, PostgreSQL ni servidores remotos.
- No utilizar autologging.
- No utilizar Model Registry ni registrar versiones o alias.
- No crear clases ni arquitecturas complejas.
- Mantener el código organizado en funciones sencillas.
- No instalar nuevas dependencias sin autorización.
- Utilizar el intérprete Python definido en AGENTS.md.
- Ejecutar el programa desde la raíz del proyecto.

## Resultado esperado

Al ejecutar:

`python -m src.comparar_modelos`

El programa debe:

1. Entrenar los tres algoritmos.
2. Registrar tres ejecuciones de entrenamiento en MLflow.
3. Registrar las métricas, parámetros, artefactos y modelos.
4. Generar una tabla comparativa.
5. Registrar una ejecución adicional con el CSV resumen.
6. Mostrar los resultados y los identificadores de las ejecuciones en la terminal.

Al finalizar, explicar brevemente cómo comparar los algoritmos en MLflow UI.