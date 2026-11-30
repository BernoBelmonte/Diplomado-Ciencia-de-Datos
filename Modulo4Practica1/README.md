
# Redes Neuronales con TensorFlow

Proyecto de investigación y aprendizaje de redes neuronales
artificiales utilizando Python, TensorFlow y Keras.

## Objetivo

Desarrollar y evaluar una red neuronal multicapa (MLP)
para predecir la conversión de campañas de marketing
utilizando datos sintéticos.

## Tecnologías

- Python 3.14
- TensorFlow / Keras (con soporte de GPU NVIDIA mediante CUDA)
- pandas y NumPy
- scikit-learn
- Jupyter Notebook
- uv (gestión de entorno y dependencias)
- Agente Claude

## Instalación

Requiere [uv](https://docs.astral.sh/uv/). Desde la raíz del repositorio,
crear el entorno `.venv/` con las versiones fijadas en `uv.lock`
(incluye el grupo `dev` con JupyterLab):

    uv sync

uv descarga Python 3.14 si no está disponible (versión fijada en
`.python-version`). No es necesario activar el entorno: `uv run`
lo utiliza automáticamente.

TensorFlow se instala con el extra `and-cuda`, que descarga en `.venv/`
las librerías CUDA 12 y cuDNN. Para usar la GPU basta con tener el driver
de NVIDIA instalado en el sistema; sin GPU, TensorFlow utiliza la CPU.
Comprobar si TensorFlow detecta la GPU:

    uv run python -c "import tensorflow as tf; print(tf.config.list_physical_devices('GPU'))"

## Ejecución

Abrir el proyecto en VS Code y seleccionar el kernel del entorno
`.venv` (`modulo4practica1 (3.14)`).

Verificar el entorno:

    uv run python scripts/verificar_entorno.py

Abrir JupyterLab:

    uv run jupyter lab

Los experimentos se encuentran en `notebooks/`.

El análisis exploratorio está en `notebooks/01_exploracion.ipynb`. Abrirlo con
el kernel del entorno `.venv` y ejecutar todas las celdas en orden.
También puede ejecutarse desde la raíz con:

    uv run jupyter nbconvert --to notebook --execute --inplace notebooks/01_exploracion.ipynb

El notebook conserva sus salidas y exporta seis gráficas en
`resultados/graficas/`, además de un registro JSON en `resultados/` con
versiones, resumen de calidad y huella SHA-256 del CSV. Cada ejecución utiliza
nombres con fecha UTC para conservar los resultados anteriores. El CSV original
no se modifica y esta etapa no entrena modelos.

La primera red neuronal (MLP 16-8-1 con Keras) está en
`notebooks/02_red_neuronal_mlp.ipynb`, que incluye una regresión logística
como modelo de referencia. Se ejecuta igual:

    uv run jupyter nbconvert --to notebook --execute --inplace notebooks/02_red_neuronal_mlp.ipynb

Tarda menos de un minuto en la GPU. Exporta cuatro gráficas (curvas de
aprendizaje, matrices de confusión, curvas ROC/PR y calibración) en
`resultados/graficas/` y guarda en `resultados/` el
modelo entrenado (`.keras`) y un registro JSON con configuración, historial de
entrenamiento y métricas de validación y prueba.

La experimentación (etapa 5) está en `notebooks/03_experimentacion_mlp.ipynb`:
compara seis configuraciones de la MLP (parada temprana, logaritmo de las
variables monetarias, pesos de clase, regularización y una red más ancha) con
5 semillas cada una, selecciona la mejor en validación, ajusta el umbral en
validación y evalúa una sola vez en prueba frente a una regresión logística.
Tarda unos 15 minutos en la GPU (en CPU sería unas 3 veces más rápido, porque
la red es muy pequeña). Guarda 4 gráficas, los 5 modelos de la configuración
elegida y un registro JSON:

    uv run jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 notebooks/03_experimentacion_mlp.ipynb

La comparación final (etapa 6) está en `notebooks/04_comparacion_resultados.ipynb`:
carga los modelos guardados (no reentrena redes), comprueba que reproducen las
métricas registradas y calcula intervalos de confianza bootstrap pareados en
prueba para la MLP inicial, la MLP final y la regresión logística, además de la
curva de ganancia acumulada. Se ejecuta en CPU en unos 2 minutos:

    uv run jupyter nbconvert --to notebook --execute --inplace notebooks/04_comparacion_resultados.ipynb

El informe científico en Word se genera a partir de los registros JSON y las
gráficas más recientes de los cuatro notebooks (no reentrena modelos). Si los
resultados dejan de respaldar alguna afirmación del texto, el script se detiene:

    uv run python scripts/generar_informe.py

Se guarda en `resultados/informes/informe_conversion_marketing.docx` y no sobrescribe
un informe existente salvo que se añada `--sobrescribir`.

## Estructura

- `data/`: dataset de conversión de campañas de marketing.
- `notebooks/`: experimentos y análisis.
- `scripts/`: utilidades Python.
- `.agents/skills/`: habilidades del agente.
- `src/modulo4practica1/`: paquete Python del proyecto.
- `pyproject.toml` y `uv.lock`: dependencias del entorno uv.
- `resultados/`: gráficas y resultados.
- `AGENTS.md`: instrucciones del agente.

## Metodología

Exploración → Preprocesamiento → Entrenamiento →
Evaluación → Experimentación → Comparación e informe.

**Nota:** los datos son sintéticos y se utilizan
exclusivamente con fines educativos e investigativos.
