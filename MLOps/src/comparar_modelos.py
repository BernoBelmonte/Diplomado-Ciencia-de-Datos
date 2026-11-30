"""Comparación de algoritmos de regresión para la calidad del vino.

Entrena LinearRegression, DecisionTreeRegressor y RandomForestRegressor con la misma
partición de entrenamiento y prueba. Cada algoritmo se registra en su propia
ejecución de MLflow, con parámetros, métricas, artefactos y modelo. Una ejecución
adicional, ``Resumen_Comparacion``, almacena la tabla comparativa.

Utiliza el experimento ``Comparacion_Modelos_Vino``, cuyos artefactos se almacenan
en la carpeta ``artifacts/`` del proyecto. Debe ejecutarse desde la raíz del
proyecto, porque la ruta de la base de datos ``mlflow.db`` es relativa.
"""

from pathlib import Path

import matplotlib

# Backend sin interfaz gráfica: las figuras solo se guardan en disco.
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeRegressor

# Las rutas se resuelven desde este archivo para no depender del directorio de ejecución.
RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
RUTA_DATOS = RAIZ_PROYECTO / "data" / "winequality-red.csv"
CARPETA_RESULTADOS = RAIZ_PROYECTO / "resultados"
RUTA_COMPARACION = CARPETA_RESULTADOS / "comparacion_modelos.csv"
VARIABLE_OBJETIVO = "quality"

TAMANO_PRUEBA = 0.2
SEMILLA = 42

URI_SEGUIMIENTO = "sqlite:///mlflow.db"
NOMBRE_EXPERIMENTO = "Comparacion_Modelos_Vino"
# MLflow necesita una URI absoluta; una ruta relativa dependería del directorio
# desde el que se ejecute el script.
URI_ARTEFACTOS = (RAIZ_PROYECTO / "artifacts").as_uri()
NOMBRE_RESUMEN = "Resumen_Comparacion"

# MLflow serializa los modelos con skops, que rechaza los tipos no declarados como
# confiables. Los árboles usan esta estructura interna. Es seguro declararla porque
# los modelos se entrenan en este mismo script, y la lista se guarda con cada
# modelo para reutilizarla al cargarlo.
TIPOS_CONFIABLES = ["sklearn.tree._tree.Tree"]


def crear_modelos():
    """Define los algoritmos que se van a comparar.

    El árbol utiliza la misma profundidad que el bosque del notebook original
    para que la diferencia entre ambos se deba al ensamble y no a la profundidad.

    Returns:
        Diccionario con el nombre de cada algoritmo y su modelo sin entrenar.
    """
    return {
        "LinearRegression": LinearRegression(),
        "DecisionTreeRegressor": DecisionTreeRegressor(
            max_depth=8, random_state=SEMILLA
        ),
        "RandomForestRegressor": RandomForestRegressor(
            n_estimators=100, max_depth=8, random_state=SEMILLA
        ),
    }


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

    La división se realiza una sola vez y se comparte entre los tres algoritmos,
    de modo que las métricas se calculan sobre las mismas observaciones.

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


def calcular_metricas(y_prueba, predicciones):
    """Calcula las métricas de regresión sobre el conjunto de prueba.

    Args:
        y_prueba: Calidad observada de prueba.
        predicciones: Calidad estimada por el modelo.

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


def guardar_grafica(y_prueba, predicciones, nombre_algoritmo, ruta):
    """Guarda una gráfica de dispersión de valores reales frente a predichos.

    Args:
        y_prueba: Calidad observada de prueba.
        predicciones: Calidad estimada por el modelo.
        nombre_algoritmo: Algoritmo que aparece en el título.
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
    eje.set_title(f"{nombre_algoritmo}: calidad real frente a predicha")
    eje.legend()
    figura.tight_layout()
    figura.savefig(ruta, dpi=100)
    # Se cierra la figura para liberar la memoria que matplotlib mantiene abierta.
    plt.close(figura)


def registrar_artefactos(y_prueba, predicciones, nombre_algoritmo):
    """Genera el CSV y la gráfica del algoritmo, y los registra en MLflow.

    Los nombres incluyen el algoritmo para que los archivos locales no se
    sobrescriban entre sí.

    Args:
        y_prueba: Calidad observada de prueba.
        predicciones: Calidad estimada por el modelo.
        nombre_algoritmo: Algoritmo evaluado.
    """
    ruta_predicciones = CARPETA_RESULTADOS / f"predicciones_{nombre_algoritmo}.csv"
    ruta_grafica = CARPETA_RESULTADOS / f"comparacion_{nombre_algoritmo}.png"
    guardar_predicciones(y_prueba, predicciones, ruta_predicciones)
    guardar_grafica(y_prueba, predicciones, nombre_algoritmo, ruta_grafica)
    mlflow.log_artifact(str(ruta_predicciones))
    mlflow.log_artifact(str(ruta_grafica))


def entrenar_y_registrar(nombre_algoritmo, modelo, datos_divididos):
    """Entrena un algoritmo y registra sus resultados en una ejecución propia.

    Args:
        nombre_algoritmo: Nombre de la ejecución y valor de la etiqueta.
        modelo: Modelo de scikit-learn sin entrenar.
        datos_divididos: Tupla con X e y de entrenamiento y de prueba.

    Returns:
        Tupla con las métricas y el identificador de la ejecución.
    """
    x_entrenamiento, x_prueba, y_entrenamiento, y_prueba = datos_divididos

    with mlflow.start_run(run_name=nombre_algoritmo) as ejecucion:
        mlflow.set_tag("algoritmo", nombre_algoritmo)
        # get_params() devuelve la configuración completa, incluidos los valores
        # por defecto, para que la comparación en MLflow no omita ningún parámetro.
        mlflow.log_params(modelo.get_params())

        modelo.fit(x_entrenamiento, y_entrenamiento)
        predicciones = modelo.predict(x_prueba)
        metricas = calcular_metricas(y_prueba, predicciones)
        mlflow.log_metrics(metricas)

        registrar_artefactos(y_prueba, predicciones, nombre_algoritmo)
        # El ejemplo de entrada permite a MLflow inferir la firma del modelo.
        mlflow.sklearn.log_model(
            sk_model=modelo,
            name=f"modelo_{nombre_algoritmo}",
            input_example=x_prueba.head(5),
            skops_trusted_types=TIPOS_CONFIABLES,
        )

    return metricas, ejecucion.info.run_id


def crear_tabla_comparacion(resultados):
    """Construye la tabla comparativa ordenada por RMSE ascendente.

    Args:
        resultados: Lista de diccionarios con el algoritmo, sus métricas y el
            identificador de la ejecución.

    Returns:
        DataFrame con una fila por algoritmo, del menor al mayor RMSE.
    """
    tabla = pd.DataFrame(resultados)
    return tabla.sort_values("RMSE").reset_index(drop=True)


def registrar_resumen(tabla):
    """Guarda la tabla comparativa y la registra en una ejecución independiente.

    Args:
        tabla: Tabla comparativa de los algoritmos.

    Returns:
        Identificador de la ejecución de resumen.
    """
    tabla.to_csv(RUTA_COMPARACION, index=False)
    with mlflow.start_run(run_name=NOMBRE_RESUMEN) as ejecucion:
        mlflow.log_artifact(str(RUTA_COMPARACION))
    return ejecucion.info.run_id


def mostrar_resultados(tabla, identificador_resumen):
    """Muestra la tabla comparativa y el algoritmo con menor RMSE.

    Args:
        tabla: Tabla comparativa ordenada por RMSE.
        identificador_resumen: Identificador de la ejecución de resumen.
    """
    print(f"\nExperimento: {NOMBRE_EXPERIMENTO}")
    print("Comparación en el conjunto de prueba (ordenada por RMSE):\n")
    print(tabla.to_string(index=False, float_format="{:.4f}".format))
    print(f"\nEjecución {NOMBRE_RESUMEN}: {identificador_resumen}")
    print(f"Tabla guardada en: {RUTA_COMPARACION.relative_to(RAIZ_PROYECTO)}")

    mejor = tabla.iloc[0]
    print(f"\nMenor RMSE: {mejor['algoritmo']} ({mejor['RMSE']:.4f}).")
    # Se evalúa con una única partición y sin validación cruzada, por lo que el
    # resultado puede depender de las observaciones que cayeron en la prueba.
    print(
        "Comparación exploratoria con una sola partición de prueba; no constituye "
        "una selección definitiva validada del modelo."
    )


def main():
    """Entrena los tres algoritmos, registra sus ejecuciones y las compara."""
    datos = cargar_datos(RUTA_DATOS)
    predictoras, objetivo = separar_variables(datos)
    datos_divididos = dividir_datos(predictoras, objetivo)

    configurar_mlflow()
    CARPETA_RESULTADOS.mkdir(exist_ok=True)

    resultados = []
    for nombre_algoritmo, modelo in crear_modelos().items():
        metricas, identificador = entrenar_y_registrar(
            nombre_algoritmo, modelo, datos_divididos
        )
        print(f"{nombre_algoritmo}: ejecución {identificador}")
        resultados.append(
            {"algoritmo": nombre_algoritmo, **metricas, "ejecucion": identificador}
        )

    tabla = crear_tabla_comparacion(resultados)
    identificador_resumen = registrar_resumen(tabla)
    mostrar_resultados(tabla, identificador_resumen)


if __name__ == "__main__":
    main()
