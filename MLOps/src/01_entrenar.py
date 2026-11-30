"""Entrenamiento y evaluación de un modelo de calidad del vino tinto.

Convierte en script el flujo de ``notebooks/calidad_vino_rojo.ipynb``: carga los
datos, separa entrenamiento y prueba, entrena un RandomForestRegressor y muestra
MAE, RMSE y R² en la terminal.

Requiere el archivo ``data/winequality-red.csv``.
"""

from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

# La ruta se resuelve desde este archivo para no depender del directorio de ejecución.
RUTA_DATOS = Path(__file__).resolve().parent.parent / "data" / "winequality-red.csv"
VARIABLE_OBJETIVO = "quality"

TAMANO_PRUEBA = 0.2
# La misma semilla controla la partición y el bosque para reproducir los resultados.
SEMILLA = 42

# Hiperparámetros del notebook original: modificarlos impide comparar las métricas.
NUMERO_ARBOLES = 100
PROFUNDIDAD_MAXIMA = 8


def cargar_datos(ruta):
    """Carga el dataset de calidad del vino.

    Args:
        ruta: Ubicación del archivo CSV.

    Returns:
        DataFrame con las variables fisicoquímicas y la calidad.

    Raises:
        FileNotFoundError: Si el archivo no existe en la ruta indicada.
    """
    # El dataset de UCI utiliza punto y coma como separador.
    return pd.read_csv(ruta, sep=";")


def separar_variables(datos):
    """Separa las variables predictoras de la variable objetivo.

    Args:
        datos: DataFrame completo del dataset.

    Returns:
        Tupla con las variables predictoras y la variable objetivo.
    """
    predictoras = datos.drop(columns=[VARIABLE_OBJETIVO])
    objetivo = datos[VARIABLE_OBJETIVO]
    return predictoras, objetivo


def dividir_datos(predictoras, objetivo):
    """Divide los datos en conjuntos de entrenamiento y prueba.

    Args:
        predictoras: Variables de entrada del modelo.
        objetivo: Calidad observada de cada vino.

    Returns:
        Lista con X de entrenamiento, X de prueba, y de entrenamiento e y de prueba.
    """
    return train_test_split(
        predictoras,
        objetivo,
        test_size=TAMANO_PRUEBA,
        random_state=SEMILLA,
    )


def entrenar_modelo(x_entrenamiento, y_entrenamiento):
    """Entrena un RandomForestRegressor con los hiperparámetros del notebook.

    Args:
        x_entrenamiento: Variables predictoras de entrenamiento.
        y_entrenamiento: Calidad observada de entrenamiento.

    Returns:
        Modelo entrenado.
    """
    modelo = RandomForestRegressor(
        n_estimators=NUMERO_ARBOLES,
        max_depth=PROFUNDIDAD_MAXIMA,
        random_state=SEMILLA,
    )
    modelo.fit(x_entrenamiento, y_entrenamiento)
    return modelo


def evaluar_modelo(modelo, x_prueba, y_prueba):
    """Calcula las métricas de regresión sobre el conjunto de prueba.

    Args:
        modelo: Modelo entrenado.
        x_prueba: Variables predictoras no utilizadas en el entrenamiento.
        y_prueba: Calidad observada de prueba.

    Returns:
        Diccionario con MAE, RMSE y R².
    """
    predicciones = modelo.predict(x_prueba)
    return {
        "MAE": mean_absolute_error(y_prueba, predicciones),
        # La raíz del MSE devuelve el error a la escala de la puntuación de calidad.
        "RMSE": mean_squared_error(y_prueba, predicciones) ** 0.5,
        "R²": r2_score(y_prueba, predicciones),
    }


def mostrar_resultados(filas_entrenamiento, filas_prueba, metricas):
    """Muestra en la terminal el tamaño de la partición y las métricas.

    Args:
        filas_entrenamiento: Cantidad de observaciones de entrenamiento.
        filas_prueba: Cantidad de observaciones de prueba.
        metricas: Diccionario con el nombre y el valor de cada métrica.
    """
    print(f"Filas de entrenamiento: {filas_entrenamiento}")
    print(f"Filas de prueba: {filas_prueba}")
    print("\nMétricas en el conjunto de prueba:")
    for nombre, valor in metricas.items():
        print(f"{nombre + ':':<6}{valor:.4f}")


def main():
    """Ejecuta el flujo completo de entrenamiento y evaluación."""
    datos = cargar_datos(RUTA_DATOS)
    predictoras, objetivo = separar_variables(datos)
    x_entrenamiento, x_prueba, y_entrenamiento, y_prueba = dividir_datos(
        predictoras, objetivo
    )

    modelo = entrenar_modelo(x_entrenamiento, y_entrenamiento)
    metricas = evaluar_modelo(modelo, x_prueba, y_prueba)

    mostrar_resultados(len(x_entrenamiento), len(x_prueba), metricas)


if __name__ == "__main__":
    main()
