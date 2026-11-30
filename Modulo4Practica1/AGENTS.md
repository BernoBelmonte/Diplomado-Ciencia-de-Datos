# Instrucciones del repositorio para agentes

## 1. Propósito y alcance

Proyecto experimental y educativo de redes neuronales con TensorFlow/Keras. El primer caso de estudio consiste en entrenar una red neuronal multicapa (MLP) para estimar la probabilidad de que un cliente convierta tras una campaña de marketing a partir de `data/marketing_conversion_practica.csv`.

Priorizar la corrección metodológica, la claridad para estudiantes y la reproducibilidad. No diseñar infraestructura de producción ni ampliar el alcance de los experimentos sin una solicitud explícita.

## 2. Entorno y dependencias

- Python previsto: **3.14** (fijado en `.python-version`); comprobar la versión real antes de asumirla.
- Gestor de entorno y dependencias: **uv**. El entorno virtual del proyecto está en `.venv/` (nombre del proyecto: `modulo4practica1`).
- Bibliotecas principales: TensorFlow/Keras (con el extra `and-cuda`, que instala en `.venv/` las librerías CUDA 12 y cuDNN para usar la GPU NVIDIA), pandas, NumPy, scikit-learn, Matplotlib, Seaborn y python-docx; JupyterLab para experimentación (grupo `dev`).
- Herramientas de trabajo: VS Code y Agente Claude.
- `pyproject.toml` declara las dependencias y `uv.lock` fija las versiones exactas. Ambos deben mantenerse sincronizados; no editar `uv.lock` a mano. No usar Conda, `requirements.txt` ni `environment.yml`.

Ejecutar Python desde la raíz del repositorio con `uv run`, que usa el entorno `.venv/` del proyecto:

```bash
uv run python --version
uv run python scripts/verificar_entorno.py
```

Para scripts adicionales:

```bash
uv run python scripts/nombre_script.py
```

Para ejecutar un notebook de forma no interactiva:

```bash
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/nombre_notebook.ipynb
```

Antes de ejecutar código que dependa de bibliotecas externas, verificar el entorno si no se ha comprobado en la sesión actual. Si uv, el entorno `.venv/` o una dependencia no están disponibles, informar el problema y no cambiar de intérprete silenciosamente.

**No crear entornos, instalar, desinstalar ni actualizar paquetes sin autorización** (esto incluye `uv add`, `uv remove`, `uv lock --upgrade` y `uv pip install`). `uv sync` solo puede usarse para reproducir el entorno a partir de `uv.lock` cuando esté autorizado. No utilizar el Python global como sustituto.

## 3. Organización del repositorio

```text
Modulo4Practica1/
├── AGENTS.md
├── README.md
├── pyproject.toml
├── uv.lock
├── .python-version
├── .gitignore
├── .agents/
│   └── skills/
│       └── generar-informe-word/
├── prompts/
├── scripts/
│   └── verificar_entorno.py
├── data/
│   └── marketing_conversion_practica.csv
├── notebooks/
├── src/
│   └── modulo4practica1/
└── resultados/
    └── graficas/
```

- `prompts/`: instrucciones reutilizables para tareas concretas.
- `scripts/`: utilidades y programas Python ejecutables.
- `data/`: fuentes originales y, cuando corresponda, derivados identificados claramente.
- `notebooks/`: experimentos, explicaciones y análisis exploratorio.
- `resultados/`: métricas, predicciones y artefactos de los experimentos.
- `resultados/graficas/`: visualizaciones exportadas.

Respetar las rutas existentes; no crear carpetas, mover archivos o reorganizar el repositorio sin necesidad justificada. Usar rutas relativas a la raíz y evitar rutas absolutas específicas de una máquina. No modificar ni sobrescribir `data/marketing_conversion_practica.csv`.

## 4. Convenciones de implementación

- Utilizar Python y las bibliotecas ya disponibles. Seguir PEP 8 y preferir nombres descriptivos.
- Mantener las soluciones pequeñas, legibles y adecuadas para docencia. Evitar abstracciones, dependencias e infraestructura innecesarias.
- Escribir comentarios técnicos concisos que expliquen decisiones, supuestos o restricciones, no lo que resulta evidente del código.
- No modificar archivos fuera del alcance de la tarea.
- Extraer funciones a `scripts/` cuando una lógica resulte reutilizable o se duplique entre notebooks; no hacerlo por rutina.

### Notebooks

Los experimentos se desarrollan preferentemente en `.ipynb`. Cada notebook debe incluir, según corresponda: título y objetivo, descripción de los datos, metodología, ejecución, resultados, interpretación y conclusiones. Utilizar Markdown para las explicaciones matemáticas y Python para el código.

Los notebooks deben poder ejecutarse en orden desde un kernel limpio, sin depender de variables de otros notebooks ni de ejecuciones fuera de secuencia. No guardar credenciales ni resultados voluminosos incrustados si no son necesarios.

## 5. Integridad de datos y metodología de ML

El caso inicial utiliza `data/marketing_conversion_practica.csv` y la variable objetivo `conversion_campania` (1 = convierte) para clasificación binaria. `id_cliente` es un identificador y no debe usarse como predictor.

Antes de entrenar:

1. Inspeccionar columnas, tipos, dimensiones, nulos, duplicados y distribución de la variable objetivo.
2. Identificar predictores apropiados, variables de identificación, posibles filtraciones de información y datos que no estarían disponibles al momento real de la predicción.
3. Definir particiones de entrenamiento, validación y prueba. Preferir particiones cronológicas cuando la estructura temporal lo requiera; evitar que el mismo cliente u observaciones dependientes contaminen distintos conjuntos.
4. Ajustar imputación, codificación, escalado, selección de variables y cualquier otra transformación **solo con los datos de entrenamiento**, y aplicar después las transformaciones aprendidas al resto.
5. Establecer una semilla y documentar las decisiones metodológicas. Aclarar que una semilla no garantiza determinismo absoluto en todos los dispositivos y operaciones.
6. Construir un modelo de referencia sencillo cuando la comparación aporte valor.

El conjunto de prueba queda reservado para la evaluación final: no utilizarlo para elegir arquitectura, hiperparámetros, umbral de decisión ni transformaciones.

## 6. Redes neuronales, entrenamiento y evaluación

- Utilizar TensorFlow con la API Keras compatible con el entorno instalado.
- Para el primer experimento, preferir una MLP sencilla con capas densas. Considerar `Sequential`, `Dense`, `Dropout` y `Adam` cuando estén justificados; no imponerlos a todos los experimentos.
- Explicar cuando sea pertinente: capas, pesos, sesgos, activaciones, función de pérdida, optimización, propagación hacia adelante, retropropagación, épocas, lotes y sobreajuste.
- Registrar arquitectura, neuronas por capa, activaciones, optimizador, tasa de aprendizaje, tamaño de lote, épocas, pérdida, semilla, particiones y métricas.
- Separar los datos de validación antes del entrenamiento y usarlos para selección de modelos o parada temprana cuando proceda.
- Mostrar curvas de pérdida de entrenamiento y validación; incorporar métricas y matriz de confusión según el experimento.
- Para la conversión de campañas, evaluar según corresponda precision, recall, F1, ROC-AUC y PR-AUC. No utilizar accuracy como única métrica, especialmente con clases desbalanceadas.
- Si se necesita un umbral para clasificar, seleccionarlo con validación y justificarlo según el propósito del análisis; nunca ajustarlo con el conjunto de prueba.
- Distinguir probabilidades emitidas por la red de probabilidades bien calibradas: evaluar calibración antes de interpretarlas como riesgos cuantitativos fiables.

Los resultados con datos sintéticos sirven como evidencia didáctica y experimental; no extrapolarlos automáticamente a decisiones comerciales reales.

## 7. Reproducibilidad y resultados

- Conservar la configuración del experimento, versiones relevantes, semillas, particiones y métricas.
- Comparar modelos utilizando las mismas particiones y criterios de evaluación.
- Guardar gráficos en `resultados/graficas/` y otros resultados en `resultados/`, con nombres que permitan identificar el experimento.
- No sobrescribir resultados anteriores ni eliminar artefactos sin autorización.
- No inventar métricas, entrenamientos ejecutados ni resultados no observados.
- Actualizar `README.md` cuando cambien comandos de uso, dependencias o estructura del proyecto.

## 8. Flujo de trabajo del agente

Para cada solicitud:

1. Leer los archivos necesarios para la tarea y respetar las instrucciones aplicables. Evitar inspecciones exhaustivas sin motivo.
2. Comprobar el entorno cuando la tarea requiera ejecutar Python; usar `scripts/verificar_entorno.py`.
3. Realizar cambios mínimos y coherentes con la etapa solicitada.
4. Ejecutar las verificaciones pertinentes, siempre que sea posible y estén autorizadas. Para notebooks, comprobar al menos la validez estructural y, cuando corresponda, su ejecución ordenada.
5. Al terminar, resumir archivos modificados, decisiones importantes, comandos ejecutados, resultados reales y limitaciones pendientes.

No avanzar automáticamente a una fase experimental nueva ni ejecutar entrenamientos prolongados sin autorización. No introducir Docker, servicios externos, APIs, credenciales, cambios destructivos o nuevas dependencias por iniciativa propia.

## 9. Etapas del proyecto

El investigador autoriza el avance entre estas etapas:

1. Exploración y comprensión del dataset.
2. Limpieza, codificación y normalización.
3. Construcción de la primera MLP.
4. Entrenamiento y evaluación.
5. Experimentación con arquitecturas e hiperparámetros.
6. Comparación e interpretación de resultados.

Una solicitud concreta dentro de una etapa permite desarrollar y comprobar sus entregables, pero no iniciar automáticamente la siguiente.

## 10. Criterios de aceptación

Una tarea se considera terminada cuando los archivos solicitados están en la ubicación correcta, el código es coherente con el entorno y la metodología, se realizaron las verificaciones pertinentes posibles y se comunicaron los resultados con precisión. 