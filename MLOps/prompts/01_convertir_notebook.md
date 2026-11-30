Analiza el notebook `notebooks/calidad_vino_rojo.ipynb` y conviértelo en un script Python llamado `src/01_entrenar.py`.

Requisitos:

1. Mantener el mismo algoritmo RandomForestRegressor.
2. Conservar las variables predictoras y la variable objetivo.
3. Separar los datos en entrenamiento y prueba utilizando test_size=0.2 y random_state=42.
4. Entrenar el modelo.
5. Calcular MAE, RMSE y R².
6. Mostrar los resultados en la terminal.
7. Organizar el código mediante funciones sencillas.
8. Incorporar un punto de entrada `if __name__ == "__main__":`.

No implementar MLflow todavía.

No modificar el notebook original.

Al finalizar, indicar cómo ejecutar el script desde la terminal.