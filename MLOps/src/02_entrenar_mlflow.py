"""Entrenamiento de un modelo de calidad del vino con seguimiento en MLflow.

Amplía el flujo de ``src/01_entrenar.py`` con MLflow Tracking: registra los
hiperparámetros y las métricas de cada ejecución en el experimento
``Calidad_Vino``. No registra el modelo entrenado ni artefactos.

Requiere el archivo ``data/winequality-red.csv`` y debe ejecutarse desde la raíz
del proyecto, porque la ruta de la base de datos ``mlflow.db`` es relativa.
"""

from pathlib import Path

import mlflow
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

# Un único diccionario alimenta el modelo y el registro en MLflow: así los valores
# registrados coinciden siempre con los utilizados en el entrenamiento.
HIPERPARAMETROS = {
    "n_estimators": 100,
    "max_depth": 8,
    "random_state": SEMILLA,
}

URI_SEGUIMIENTO = "sqlite:///mlflow.db"
NOMBRE_EXPERIMENTO = "Calidad_Vino"


def configurar_mlflow():
    """Configura la base de datos local y selecciona el experimento.

    MLflow crea el experimento si todavía no existe.
    """
    mlflow.set_tracking_uri(URI_SEGUIMIENTO)
    mlflow.set_experiment(NOMBRE_EXPERIMENTO)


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
    modelo = RandomForestRegressor(**HIPERPARAMETROS)
    modelo.fit(x_entrenamiento, y_entrenamiento)
    return modelo


def evaluar_modelo(modelo, x_prueba, y_prueba):
    """Calcula las métricas de regresión sobre el conjunto de prueba.

    Args:
        modelo: Modelo entrenado.
        x_prueba: Variables predictoras no utilizadas en el entrenamiento.
        y_prueba: Calidad observada de prueba.

    Returns:
        Diccionario con MAE, RMSE y R2.
    """
    predicciones = modelo.predict(x_prueba)
    return {
        "MAE": mean_absolute_error(y_prueba, predicciones),
        # La raíz del MSE devuelve el error a la escala de la puntuación de calidad.
        "RMSE": mean_squared_error(y_prueba, predicciones) ** 0.5,
        "R2": r2_score(y_prueba, predicciones),
    }


def registrar_resultados(hiperparametros, metricas):
    """Registra hiperparámetros y métricas en la ejecución activa de MLflow.

    Args:
        hiperparametros: Configuración utilizada para entrenar el modelo.
        metricas: Diccionario con el nombre y el valor de cada métrica.
    """
    mlflow.log_params(hiperparametros)
    mlflow.log_metrics(metricas)


def mostrar_resultados(
    filas_entrenamiento, filas_prueba, metricas, identificador_ejecucion
):
    """Muestra en la terminal la partición, las métricas y la ejecución.

    Args:
        filas_entrenamiento: Cantidad de observaciones de entrenamiento.
        filas_prueba: Cantidad de observaciones de prueba.
        metricas: Diccionario con el nombre y el valor de cada métrica.
        identificador_ejecucion: Identificador asignado por MLflow.
    """
    print(f"Filas de entrenamiento: {filas_entrenamiento}")
    print(f"Filas de prueba: {filas_prueba}")
    print("\nMétricas en el conjunto de prueba:")
    for nombre, valor in metricas.items():
        print(f"{nombre + ':':<6}{valor:.4f}")
    print(f"\nExperimento: {NOMBRE_EXPERIMENTO}")
    print(f"Identificador de la ejecución: {identificador_ejecucion}")


def main():
    """Ejecuta el entrenamiento, la evaluación y el registro en MLflow."""
    datos = cargar_datos(RUTA_DATOS)
    predictoras, objetivo = separar_variables(datos)
    x_entrenamiento, x_prueba, y_entrenamiento, y_prueba = dividir_datos(
        predictoras, objetivo
    )

    configurar_mlflow()
    # El entrenamiento se incluye en la ejecución para que MLflow registre su
    # duración y la marque como fallida si se produce un error.
    with mlflow.start_run() as ejecucion:
        modelo = entrenar_modelo(x_entrenamiento, y_entrenamiento)
        metricas = evaluar_modelo(modelo, x_prueba, y_prueba)
        registrar_resultados(HIPERPARAMETROS, metricas)

    mostrar_resultados(
        len(x_entrenamiento), len(x_prueba), metricas, ejecucion.info.run_id
    )


if __name__ == "__main__":
    main()
