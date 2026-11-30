"""Entrenamiento con hiperparámetros configurables y seguimiento en MLflow.

Amplía el flujo de ``src/02_entrenar_mlflow.py`` para recibir desde la terminal
los hiperparámetros del RandomForestRegressor. Cada ejecución genera un registro
independiente en el experimento ``Calidad_Vino``, comparable desde la interfaz de
MLflow. No registra el modelo entrenado ni artefactos.

Requiere el archivo ``data/winequality-red.csv`` y debe ejecutarse desde la raíz
del proyecto, porque la ruta de la base de datos ``mlflow.db`` es relativa.
"""

import argparse
from pathlib import Path

import mlflow
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

# La ruta se resuelve desde este archivo para no depender del directorio de ejecución.
RUTA_DATOS = Path(__file__).resolve().parent.parent / "data" / "winequality-red.csv"
VARIABLE_OBJETIVO = "quality"

# La partición y la semilla no son configurables: si cambiaran entre ejecuciones,
# las diferencias en las métricas no podrían atribuirse a los hiperparámetros.
TAMANO_PRUEBA = 0.2
SEMILLA = 42

# Valores del notebook original, utilizados cuando no se indican argumentos.
NUMERO_ARBOLES = 100
PROFUNDIDAD_MAXIMA = 8

URI_SEGUIMIENTO = "sqlite:///mlflow.db"
NOMBRE_EXPERIMENTO = "Calidad_Vino"


def entero_positivo(texto):
    """Convierte un argumento de la terminal en un entero mayor que cero.

    Args:
        texto: Valor recibido desde la terminal.

    Returns:
        Valor convertido a entero.

    Raises:
        argparse.ArgumentTypeError: Si el valor no es un entero positivo.
    """
    try:
        valor = int(texto)
    except ValueError:
        valor = 0
    # Se valida antes de iniciar MLflow para no registrar ejecuciones fallidas.
    if valor < 1:
        raise argparse.ArgumentTypeError(
            f"se esperaba un entero positivo y se recibió '{texto}'"
        )
    return valor


def leer_argumentos():
    """Lee los hiperparámetros indicados en la terminal.

    Returns:
        Espacio de nombres con ``n_estimators`` y ``max_depth``.
    """
    analizador = argparse.ArgumentParser(
        description="Entrena un RandomForestRegressor y lo registra en MLflow."
    )
    analizador.add_argument(
        "--n_estimators",
        type=entero_positivo,
        default=NUMERO_ARBOLES,
        help="cantidad de árboles del bosque (por defecto: %(default)s)",
    )
    analizador.add_argument(
        "--max_depth",
        type=entero_positivo,
        default=PROFUNDIDAD_MAXIMA,
        help="profundidad máxima de cada árbol (por defecto: %(default)s)",
    )
    return analizador.parse_args()


def configurar_mlflow():
    """Configura la base de datos local y selecciona el experimento.

    MLflow crea el experimento si todavía no existe.
    """
    mlflow.set_tracking_uri(URI_SEGUIMIENTO)
    mlflow.set_experiment(NOMBRE_EXPERIMENTO)


def crear_nombre_ejecucion(hiperparametros):
    """Genera un nombre que identifica la configuración de la ejecución.

    Args:
        hiperparametros: Configuración utilizada para entrenar el modelo.

    Returns:
        Nombre con el algoritmo, la cantidad de árboles y la profundidad.
    """
    return (
        f"RandomForest_arboles-{hiperparametros['n_estimators']}"
        f"_profundidad-{hiperparametros['max_depth']}"
    )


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


def entrenar_modelo(x_entrenamiento, y_entrenamiento, hiperparametros):
    """Entrena un RandomForestRegressor con los hiperparámetros indicados.

    Args:
        x_entrenamiento: Variables predictoras de entrenamiento.
        y_entrenamiento: Calidad observada de entrenamiento.
        hiperparametros: Configuración del modelo.

    Returns:
        Modelo entrenado.
    """
    modelo = RandomForestRegressor(**hiperparametros)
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


def mostrar_resultados(hiperparametros, metricas, informacion_ejecucion):
    """Muestra en la terminal la configuración, las métricas y la ejecución.

    Args:
        hiperparametros: Configuración utilizada para entrenar el modelo.
        metricas: Diccionario con el nombre y el valor de cada métrica.
        informacion_ejecucion: Datos de la ejecución asignados por MLflow.
    """
    print("Hiperparámetros:")
    for nombre, valor in hiperparametros.items():
        print(f"{nombre + ':':<14}{valor}")
    print("\nMétricas en el conjunto de prueba:")
    for nombre, valor in metricas.items():
        print(f"{nombre + ':':<14}{valor:.4f}")
    print(f"\nExperimento: {NOMBRE_EXPERIMENTO}")
    print(f"Nombre de la ejecución: {informacion_ejecucion.run_name}")
    print(f"Identificador de la ejecución: {informacion_ejecucion.run_id}")


def main():
    """Ejecuta un experimento con los hiperparámetros de la terminal."""
    argumentos = leer_argumentos()
    # El mismo diccionario configura el modelo y se registra en MLflow, de modo que
    # los valores registrados coinciden con los utilizados en el entrenamiento.
    hiperparametros = {
        "n_estimators": argumentos.n_estimators,
        "max_depth": argumentos.max_depth,
        "random_state": SEMILLA,
    }

    datos = cargar_datos(RUTA_DATOS)
    predictoras, objetivo = separar_variables(datos)
    x_entrenamiento, x_prueba, y_entrenamiento, y_prueba = dividir_datos(
        predictoras, objetivo
    )

    configurar_mlflow()
    # El entrenamiento se incluye en la ejecución para que MLflow registre su
    # duración y la marque como fallida si se produce un error.
    with mlflow.start_run(
        run_name=crear_nombre_ejecucion(hiperparametros)
    ) as ejecucion:
        modelo = entrenar_modelo(x_entrenamiento, y_entrenamiento, hiperparametros)
        metricas = evaluar_modelo(modelo, x_prueba, y_prueba)
        registrar_resultados(hiperparametros, metricas)

    mostrar_resultados(hiperparametros, metricas, ejecucion.info)


if __name__ == "__main__":
    main()
