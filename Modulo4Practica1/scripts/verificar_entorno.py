"""Verifica el entorno uv del proyecto.

Uso (desde la raíz del repositorio):
    uv run python scripts/verificar_entorno.py
"""

import os
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

# Nombre de distribución (pip) de cada dependencia relevante del proyecto.
PAQUETES = [
    "tensorflow",
    "pandas",
    "numpy",
    "scikit-learn",
    "scipy",
    "matplotlib",
    "seaborn",
    "python-docx",
    "ipykernel",
    "jupyterlab",
    "nbconvert",
]

RAIZ = Path(__file__).resolve().parent.parent

print(f"Python: {sys.version.split()[0]}")
print(f"Ejecutable: {sys.executable}")
print(f"Entorno virtual: {sys.prefix}")
print(f"UV_PROJECT_ENVIRONMENT: {os.environ.get('UV_PROJECT_ENVIRONMENT', 'no definido (se usa .venv/)')}")

venv_esperado = (RAIZ / ".venv").resolve()
en_venv_proyecto = Path(sys.prefix).resolve() == venv_esperado
print(f"Usa el .venv del proyecto: {'sí' if en_venv_proyecto else 'NO'}")

print("\nDependencias:")
faltantes = []
for paquete in PAQUETES:
    try:
        print(f"  {paquete:<14} {version(paquete)}")
    except PackageNotFoundError:
        print(f"  {paquete:<14} NO INSTALADO")
        faltantes.append(paquete)

# Keras puede venir integrado en TensorFlow sin distribución propia,
# por eso se comprueba mediante importación y no con metadatos.
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
try:
    import tensorflow as tf

    print(f"  {'keras':<14} {getattr(tf.keras, '__version__', 'integrado en tensorflow')}")

    # La GPU es opcional: sin ella TensorFlow usa la CPU, así que solo se informa.
    gpus = tf.config.list_physical_devices("GPU")
    if gpus:
        nombres = [tf.config.experimental.get_device_details(g).get("device_name", g.name) for g in gpus]
        print(f"\nGPU detectada por TensorFlow: {', '.join(nombres)}")
    else:
        print("\nGPU: no detectada; TensorFlow usará la CPU (revisar el driver de NVIDIA si se esperaba GPU).")
except Exception as error:  # noqa: BLE001 - informar cualquier fallo de importación
    print(f"  {'keras':<14} ERROR al importar tensorflow.keras: {error}")
    faltantes.append("keras")

if faltantes or not en_venv_proyecto:
    print("\nEntorno incompleto.")
    if faltantes:
        print(f"Faltan: {', '.join(faltantes)}")
    sys.exit(1)

print("\nEntorno listo.")
