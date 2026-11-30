"""Administración de versiones del modelo de calidad del vino en Model Registry.

Permite registrar como nueva versión de ``Calidad_Vino_Modelo`` un modelo ya
almacenado en MLflow, listar las versiones, asignar el alias ``champion`` y
consultar qué versión lo tiene. No entrena modelos: trabaja con los modelos
registrados en ejecuciones anteriores, identificados por su Model ID
(``m-...``).

Cada invocación realiza una sola operación, de modo que listar o consultar nunca
crea versiones. Debe ejecutarse desde la raíz del proyecto, porque la ruta de la
base de datos ``mlflow.db`` es relativa.
"""

import argparse

import mlflow
from mlflow import MlflowClient
from mlflow.entities import LoggedModelStatus
from mlflow.exceptions import MlflowException

URI_SEGUIMIENTO = "sqlite:///mlflow.db"
NOMBRE_MODELO = "Calidad_Vino_Modelo"
ALIAS_CAMPEON = "champion"
# Código con el que MLflow indica que una entidad consultada no existe.
CODIGO_NO_EXISTE = "RESOURCE_DOES_NOT_EXIST"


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
    if valor < 1:
        raise argparse.ArgumentTypeError(
            f"se esperaba un número de versión positivo y se recibió '{texto}'"
        )
    return valor


def leer_argumentos():
    """Lee la operación solicitada en la terminal.

    Las opciones son excluyentes y una es obligatoria, para que cada invocación
    realice exactamente una operación.

    Returns:
        Espacio de nombres con la opción indicada.
    """
    analizador = argparse.ArgumentParser(
        description=f"Administra las versiones de '{NOMBRE_MODELO}' en MLflow."
    )
    operaciones = analizador.add_mutually_exclusive_group(required=True)
    operaciones.add_argument(
        "--model_id",
        help="registra como nueva versión el modelo almacenado con este ID (m-...)",
    )
    operaciones.add_argument(
        "--listar",
        action="store_true",
        help="muestra todas las versiones registradas y sus alias",
    )
    operaciones.add_argument(
        "--champion",
        type=entero_positivo,
        metavar="VERSION",
        help=f"asigna el alias '{ALIAS_CAMPEON}' a la versión indicada",
    )
    operaciones.add_argument(
        "--consultar_champion",
        action="store_true",
        help=f"muestra la versión que tiene el alias '{ALIAS_CAMPEON}'",
    )
    return analizador.parse_args()


def no_existe(error):
    """Indica si una excepción de MLflow corresponde a una entidad inexistente.

    Args:
        error: Excepción lanzada por MLflow.

    Returns:
        True si la entidad consultada no existe.
    """
    return error.error_code == CODIGO_NO_EXISTE


def obtener_modelo_registrado(cliente):
    """Obtiene el Registered Model, si ya fue creado.

    Args:
        cliente: Cliente de MLflow.

    Returns:
        Registered Model ``Calidad_Vino_Modelo``, o None si todavía no existe.

    Raises:
        MlflowException: Si la consulta falla por otro motivo.
    """
    try:
        return cliente.get_registered_model(NOMBRE_MODELO)
    except MlflowException as error:
        if no_existe(error):
            return None
        raise


def validar_modelo_almacenado(cliente, identificador_modelo):
    """Comprueba que el modelo exista y se haya almacenado completo.

    Un modelo en estado distinto de READY corresponde a una ejecución que falló
    al guardarlo, por lo que sus archivos pueden faltar.

    Args:
        cliente: Cliente de MLflow.
        identificador_modelo: Model ID asignado por MLflow (``m-...``).

    Raises:
        ValueError: Si el modelo no existe o no está listo.
        MlflowException: Si la consulta falla por otro motivo.
    """
    try:
        modelo = cliente.get_logged_model(identificador_modelo)
    except MlflowException as error:
        if no_existe(error):
            raise ValueError(
                f"No existe ningún modelo almacenado con el ID '{identificador_modelo}'."
            ) from error
        raise
    if modelo.status != LoggedModelStatus.READY:
        raise ValueError(
            f"El modelo '{identificador_modelo}' está en estado '{modelo.status}' "
            "y no puede registrarse."
        )


def registrar_version(cliente, identificador_modelo):
    """Registra un modelo almacenado como nueva versión de Calidad_Vino_Modelo.

    ``mlflow.register_model()`` crea el Registered Model la primera vez y, en las
    siguientes, añade una versión. Registrar dos veces el mismo Model ID genera
    dos versiones distintas.

    Args:
        cliente: Cliente de MLflow.
        identificador_modelo: Model ID asignado por MLflow (``m-...``).
    """
    validar_modelo_almacenado(cliente, identificador_modelo)
    version = mlflow.register_model(f"models:/{identificador_modelo}", NOMBRE_MODELO)
    print(f"Modelo registrado: {version.name}")
    print(f"Versión creada: {version.version}")
    print(f"Origen: {version.source}")


def listar_versiones(cliente):
    """Muestra las versiones de Calidad_Vino_Modelo con su origen y sus alias.

    Args:
        cliente: Cliente de MLflow.
    """
    modelo_registrado = obtener_modelo_registrado(cliente)
    if modelo_registrado is None:
        print(f"El modelo '{NOMBRE_MODELO}' todavía no tiene versiones registradas.")
        return

    # search_model_versions() no devuelve los alias de cada versión; se obtienen
    # del Registered Model, que guarda la relación alias -> versión.
    alias_por_version = {}
    for alias, numero in modelo_registrado.aliases.items():
        alias_por_version.setdefault(str(numero), []).append(alias)

    versiones = cliente.search_model_versions(f"name = '{NOMBRE_MODELO}'")
    # La búsqueda no garantiza un orden; se ordena numéricamente por versión.
    versiones = sorted(versiones, key=lambda version: int(version.version))

    print(f"Versiones de '{NOMBRE_MODELO}':\n")
    for version in versiones:
        alias = ", ".join(alias_por_version.get(str(version.version), [])) or "-"
        print(f"Versión {version.version}")
        print(f"  Origen: {version.source}")
        print(f"  Alias:  {alias}")


def asignar_campeon(cliente, numero_version):
    """Asigna el alias champion a una versión existente.

    Si el alias ya apuntaba a otra versión, MLflow lo traslada a la nueva.

    Args:
        cliente: Cliente de MLflow.
        numero_version: Versión que recibirá el alias.

    Raises:
        ValueError: Si el modelo registrado o la versión no existen.
        MlflowException: Si la consulta falla por otro motivo.
    """
    if obtener_modelo_registrado(cliente) is None:
        raise ValueError(
            f"El modelo '{NOMBRE_MODELO}' todavía no existe. Registre una versión "
            "con --model_id."
        )
    try:
        cliente.get_model_version(NOMBRE_MODELO, str(numero_version))
    except MlflowException as error:
        if no_existe(error):
            raise ValueError(
                f"La versión {numero_version} de '{NOMBRE_MODELO}' no existe. "
                "Consulte las versiones con --listar."
            ) from error
        raise

    cliente.set_registered_model_alias(NOMBRE_MODELO, ALIAS_CAMPEON, numero_version)
    print(
        f"Alias '{ALIAS_CAMPEON}' asignado a la versión {numero_version} "
        f"de '{NOMBRE_MODELO}'."
    )


def consultar_campeon(cliente):
    """Muestra la versión que tiene actualmente el alias champion.

    Args:
        cliente: Cliente de MLflow.

    """
    modelo_registrado = obtener_modelo_registrado(cliente)
    if modelo_registrado is None:
        print(f"El modelo '{NOMBRE_MODELO}' todavía no existe.")
        return
    # Se comprueba antes de consultar porque MLflow informa la ausencia del alias
    # como parámetro inválido, no como recurso inexistente.
    if ALIAS_CAMPEON not in modelo_registrado.aliases:
        print(
            f"El alias '{ALIAS_CAMPEON}' todavía no está asignado. "
            "Utilice --champion VERSION."
        )
        return

    version = cliente.get_model_version_by_alias(NOMBRE_MODELO, ALIAS_CAMPEON)
    print(f"Modelo: {version.name}")
    print(f"Versión con alias '{ALIAS_CAMPEON}': {version.version}")
    print(f"Origen: {version.source}")
    print(f"URI: models:/{NOMBRE_MODELO}@{ALIAS_CAMPEON}")


def main():
    """Ejecuta la operación solicitada sobre el Model Registry."""
    argumentos = leer_argumentos()
    mlflow.set_tracking_uri(URI_SEGUIMIENTO)
    cliente = MlflowClient()

    try:
        if argumentos.model_id:
            registrar_version(cliente, argumentos.model_id)
        elif argumentos.listar:
            listar_versiones(cliente)
        elif argumentos.champion:
            asignar_campeon(cliente, argumentos.champion)
        else:
            consultar_campeon(cliente)
    except ValueError as error:
        # Los errores previstos se muestran sin traza y con código de salida 1.
        raise SystemExit(f"Error: {error}") from None


if __name__ == "__main__":
    main()
