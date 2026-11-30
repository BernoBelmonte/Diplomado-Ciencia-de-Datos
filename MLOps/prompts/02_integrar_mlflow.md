Lee el archivo `src/01_entrenar.py` y crea `src/02_entrenar_mlflow.py` para incorporar MLflow Tracking básico al entrenamiento existente.

### Requisitos

1. Mantener el entrenamiento y la evaluación del modelo RandomForestRegressor.
2. Configurar MLflow con `mlflow.set_tracking_uri("sqlite:///mlflow.db")`.
3. Crear o seleccionar el experimento `Calidad_Vino`.
4. Utilizar `mlflow.start_run()` para registrar una ejecución.
5. Registrar los hiperparámetros:
   - n_estimators
   - max_depth
   - random_state
6. Registrar las métricas calculadas:
   - MAE
   - RMSE
   - R2
7. Mostrar las métricas y el identificador de la ejecución en la terminal.
8. Conservar la estructura de funciones existente.

### Restricciones

- No registrar el modelo entrenado.
- No utilizar `mlflow.sklearn.log_model()`.
- No utilizar autologging.
- No registrar artefactos.
- No crear la carpeta `mlruns`.
- No configurar servidores externos.
- No modificar el notebook original.
- No incorporar dependencias adicionales, excepto MLflow si todavía no está incluido.

### Resultado esperado

Al ejecutar `python -m src.02_entrenar_mlflow`, se debe registrar un experimento en la base de datos SQLite `mlflow.db`.

Al finalizar, explicar brevemente las instrucciones incorporadas y cómo ejecutar el entrenamiento.

