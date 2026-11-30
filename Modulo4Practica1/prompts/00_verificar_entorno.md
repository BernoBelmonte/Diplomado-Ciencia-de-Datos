# Verificación del entorno Python

Lee AGENTS.md antes de comenzar.

## Objetivo

Verificar que el entorno de desarrollo esté
preparado para trabajar con TensorFlow y Keras.

## Instrucciones

1. Revisa la estructura del proyecto.
2. Ejecuta el script:

   uv run python scripts/verificar_entorno.py

3. Comprueba:
   - Versión de Python.
   - Entorno uv del proyecto (`.venv/`) en uso.
   - TensorFlow y Keras.
   - pandas y NumPy.
   - scikit-learn.
   - Matplotlib.
   - Jupyter e ipykernel.

4. Identifica bibliotecas faltantes.

## Restricciones

- No instales bibliotecas.
- No crees entornos nuevos ni ejecutes `uv add`, `uv sync` o `uv pip install`.
- No modifiques archivos.

## Entregable

indica si está preparado para comenzar.
