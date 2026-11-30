"""Entrenamiento con registro de artefactos y del modelo en MLflow.

Amplía el flujo de ``src/03_entrenar_experimentos.py``: además de los
hiperparámetros y las métricas, cada ejecución registra un CSV con las
predicciones, una gráfica de valores reales frente a predichos y el modelo
entrenado. Utiliza el experimento ``Calidad_Vino_Artefactos``, cuyos artefactos se
almacenan en la carpeta ``artifacts/`` del proyecto.

Requiere el archivo ``data/winequality-red.csv`` y debe ejecutarse desde la raíz
del proyecto, porque la ruta de la base de datos ``mlflow.db`` es relativa.
"""

import argparse
from pathlib import Path

import matplotlib

# Backend sin interfaz gráfica: la figura solo se guarda en disco.
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

# Las rutas se resuelven desde este archivo para no depender del directorio de ejecución.
RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
RUTA_DATOS = RAIZ_PROYECTO / "data" / "winequality-red.csv"
CARPETA_RESULTADOS = RAIZ_PROYECTO / "resultados"
RUTA_PREDICCIONES = CARPETA_RESULTADOS / "predicciones.csv"
RUTA_GRAFICA = CARPETA_RESULTADOS / "comparacion.png"
VARIABLE_OBJETIVO = "quality"

# La partición y la semilla no son configurables: si cambiaran entre ejecuciones,
# las diferencias en las métricas no podrían atribuirse a los hiperparámetros.
TAMANO_PRUEBA = 0.2
SEMILLA = 42

# Valores del notebook original, utilizados cuando no se indican argumentos.
NUMERO_ARBOLES = 100
PROFUNDIDAD_MAXIMA = 8

URI_SEGUIMIENTO = "sqlite:///mlflow.db"
NOMBRE_EXPERIMENTO = "Calidad_Vino_Artefactos"
# MLflow necesita una URI absoluta; una ruta relativa dependería del directorio
# desde el que se ejecute el script.
URI_ARTEFACTOS = (RAIZ_PROYECTO / "artifacts").as_uri()
NOMBRE_MODELO = "modelo_random_forest"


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
        description=(
            "Entrena un RandomForestRegressor y registra en MLflow sus métricas, "
            "artefactos y el modelo."
        )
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
    """Configura la base de datos local y el experimento con artefactos propios.

    La ubicación de artefactos solo puede fijarse al crear el experimento. Por eso,
    si ya existe, se verifica en lugar de modificarlo.

    Raises:
        RuntimeError: Si el experimento existe pero está eliminado o almacena sus
            artefactos en otra ubicación.
    """
    mlflow.set_tracking_uri(URI_SEGUIMIENTO)
    experimento = mlflow.get_experiment_by_name(NOMBRE_EXPERIMENTO)

    if experimento is None:
        identificador = mlflow.create_experiment(
            NOMBRE_EXPERIMENTO, artifact_location=URI_ARTEFACTOS
        )
    else:
        # Un experimento eliminado conserva su nombre y no admite nuevas ejecuciones.
        if experimento.lifecycle_stage == "deleted":
            raise RuntimeError(
                f"El experimento '{NOMBRE_EXPERIMENTO}' está eliminado. "
                "Restáurelo desde MLflow antes de continuar."
            )
        if experimento.artifact_location != URI_ARTEFACTOS:
            raise RuntimeError(
                f"El experimento '{NOMBRE_EXPERIMENTO}' guarda sus artefactos en "
                f"'{experimento.artifact_location}' en lugar de '{URI_ARTEFACTOS}'."
            )
        identificador = experimento.experiment_id

    mlflow.set_experiment(experiment_id=identificador)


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


def evaluar_modelo(y_prueba, predicciones):
    """Calcula las métricas de regresión sobre el conjunto de prueba.

    Recibe las predicciones ya calculadas porque también se utilizan para generar
    el CSV y la gráfica.

    Args:
        y_prueba: Calidad observada de prueba.
        predicciones: Calidad estimada por el modelo para el conjunto de prueba.

    Returns:
        Diccionario con MAE, RMSE y R2.
    """
    return {
        "MAE": mean_absolute_error(y_prueba, predicciones),
        # La raíz del MSE devuelve el error a la escala de la puntuación de calidad.
        "RMSE": mean_squared_error(y_prueba, predicciones) ** 0.5,
        "R2": r2_score(y_prueba, predicciones),
    }


def guardar_predicciones(y_prueba, predicciones, ruta):
    """Guarda en un CSV los valores reales y predichos del conjunto de prueba.

    Args:
        y_prueba: Calidad observada de prueba.
        predicciones: Calidad estimada por el modelo.
        ruta: Ubicación del archivo CSV.
    """
    tabla = pd.DataFrame({"real": y_prueba.to_numpy(), "prediccion": predicciones})
    tabla.to_csv(ruta, index=False)


def guardar_grafica(y_prueba, predicciones, ruta):
    """Guarda una gráfica de dispersión de valores reales frente a predichos.

    Args:
        y_prueba: Calidad observada de prueba.
        predicciones: Calidad estimada por el modelo.
        ruta: Ubicación del archivo PNG.
    """
    figura, eje = plt.subplots(figsize=(6, 6))
    eje.scatter(y_prueba, predicciones, alpha=0.5)

    # La diagonal representa la predicción perfecta: cuanto más cerca estén los
    # puntos, menor es el error.
    limites = [
        min(y_prueba.min(), predicciones.min()),
        max(y_prueba.max(), predicciones.max()),
    ]
    eje.plot(limites, limites, linestyle="--", color="gray", label="Predicción perfecta")

    eje.set_xlabel("Calidad real")
    eje.set_ylabel("Calidad predicha")
    eje.set_title("Calidad real frente a predicha")
    eje.legend()
    figura.tight_layout()
    figura.savefig(ruta, dpi=100)
    # Se cierra la figura para liberar la memoria que matplotlib mantiene abierta.
    plt.close(figura)


def registrar_resultados(hiperparametros, metricas):
    """Registra hiperparámetros y métricas en la ejecución activa de MLflow.

    Args:
        hiperparametros: Configuración utilizada para entrenar el modelo.
        metricas: Diccionario con el nombre y el valor de cada métrica.
    """
    mlflow.log_params(hiperparametros)
    mlflow.log_metrics(metricas)


def registrar_artefactos(y_prueba, predicciones):
    """Genera el CSV y la gráfica, y los registra en la ejecución activa.

    Los archivos locales de ``resultados/`` se sobrescriben en cada ejecución; la
    copia de cada ejecución queda almacenada en MLflow.

    Args:
        y_prueba: Calidad observada de prueba.
        predicciones: Calidad estimada por el modelo.
    """
    CARPETA_RESULTADOS.mkdir(exist_ok=True)
    guardar_predicciones(y_prueba, predicciones, RUTA_PREDICCIONES)
    guardar_grafica(y_prueba, predicciones, RUTA_GRAFICA)
    mlflow.log_artifact(str(RUTA_PREDICCIONES))
    mlflow.log_artifact(str(RUTA_GRAFICA))


def registrar_modelo(modelo, ejemplo_entrada):
    """Registra el modelo entrenado en la ejecución activa, sin Model Registry.

    Args:
        modelo: Modelo entrenado.
        ejemplo_entrada: Muestra de variables predictoras.

    Returns:
        Información del modelo registrado, incluida su URI.
    """
    # El ejemplo de entrada permite a MLflow inferir la firma del modelo, es decir,
    # las columnas y los tipos que espera recibir en la inferencia.
    # MLflow serializa con skops, que rechaza los tipos no declarados como
    # confiables. Se declara solo la estructura interna de los árboles, porque el
    # modelo se entrena en este mismo script. La lista se guarda con el modelo y
    # se reutiliza al cargarlo.
    return mlflow.sklearn.log_model(
        sk_model=modelo,
        name=NOMBRE_MODELO,
        input_example=ejemplo_entrada,
        skops_trusted_types=["sklearn.tree._tree.Tree"],
    )


def mostrar_resultados(hiperparametros, metricas, informacion_ejecucion, uri_modelo):
    """Muestra en la terminal la configuración, las métricas y las ubicaciones.

    Args:
        hiperparametros: Configuración utilizada para entrenar el modelo.
        metricas: Diccionario con el nombre y el valor de cada métrica.
        informacion_ejecucion: Datos de la ejecución asignados por MLflow.
        uri_modelo: URI del modelo registrado.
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
    print(f"Ubicación de los artefactos: {informacion_ejecucion.artifact_uri}")
    print(f"URI del modelo: {uri_modelo}")


def main():
    """Ejecuta el entrenamiento y registra métricas, artefactos y modelo."""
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
        predicciones = modelo.predict(x_prueba)
        metricas = evaluar_modelo(y_prueba, predicciones)
        registrar_resultados(hiperparametros, metricas)
        registrar_artefactos(y_prueba, predicciones)
        informacion_modelo = registrar_modelo(modelo, x_prueba.head(5))

    mostrar_resultados(
        hiperparametros, metricas, ejecucion.info, informacion_modelo.model_uri
    )


if __name__ == "__main__":
    main()
