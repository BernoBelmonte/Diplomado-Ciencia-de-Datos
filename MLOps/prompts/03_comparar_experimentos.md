Lee el archivo  `src/02_entrenar_mlflow.py` y en base a este crea `src/03_entrenar_experimentos.py` para permitir la ejecución de múltiples experimentos con diferentes hiperparámetros de RandomForestRegressor.

### Requisitos

1. Incorporar argparse para recibir parámetros desde la terminal.
2. Permitir configurar:
   - --n_estimators
   - --max_depth
3. Mantener random_state=42.
4. Utilizar siempre el mismo dataset y la misma división entrenamiento/prueba.
5. Registrar los hiperparámetros de cada ejecución utilizando MLflow.
6. Registrar MAE, RMSE y R2.
7. Crear un nombre descriptivo para cada ejecución.
8. Mantener el experimento `Calidad_Vino`.
9. Mostrar los resultados en la terminal.

### Restricciones

- No utilizar GridSearchCV ni optimización automática.
- No registrar modelos ni artefactos.
- No generar carpetas adicionales.
- No modificar el notebook original.
- Mantener SQLite como almacenamiento local.
- No cambiar la configuración del entorno Python.

### Resultado esperado

Cada ejecución debe generar un nuevo registro en MLflow para poder comparar los resultados desde la interfaz gráfica.