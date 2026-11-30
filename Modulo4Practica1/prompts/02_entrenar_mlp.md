
# Primera red neuronal multicapa

Lee AGENTS.md antes de comenzar.

## Objetivo

Desarrollar un notebook para
entrenar una red neuronal multicapa (MLP)
utilizando TensorFlow y Keras.

## Dataset

data/marketing_conversion_practica.csv

## Notebook de salida

notebooks/02_red_neuronal_mlp.ipynb

## Problema

Clasificación binaria.

Variable objetivo:
conversion_campania (1 = convierte tras la campaña)

## Actividades

1. Cargar el dataset.
2. Separar variables predictoras y objetivo.
3. Excluir id_cliente.
4. Dividir los datos en entrenamiento,
   validación y prueba.
5. Codificar variables categóricas.
6. Normalizar variables numéricas.
7. Preparar las entradas para TensorFlow.
8. Construir una red neuronal con Keras.
9. Compilar y entrenar el modelo.
10. Visualizar las curvas de aprendizaje.
11. Evaluar el modelo.
12. Interpretar los resultados.

## Arquitectura inicial

Utilizar keras.Sequential:

- Entrada según características.
- Dense(16, activation="relu").
- Dense(8, activation="relu").
- Dense(1, activation="sigmoid").

## Entrenamiento

- Optimizador: Adam.
- Pérdida: binary_crossentropy.
- Épocas iniciales: 30.
- Batch size: 32.
- Semilla: 42.

## Evaluación

Calcular:

- Accuracy.
- Precision.
- Recall.
- F1-score.
- Matriz de confusión.
- ROC-AUC.
- PR-AUC.

## Reglas metodológicas

- Evitar fugas de información.
- Ajustar transformadores solo con
  los datos de entrenamiento.
- Utilizar validación para analizar
  el entrenamiento y seleccionar ajustes.
- Reservar prueba para evaluación final.
- No modificar el CSV original.
- No inventar métricas.
- Documentar limitaciones del dataset.

## Estructura del notebook

- Objetivo del experimento.
- Fundamento de la arquitectura.
- Preparación de datos.
- Construcción de la red.
- Entrenamiento.
- Evaluación.
- Visualizaciones.
- Conclusiones.

## Entregable

Notebook funcional, documentado,
ejecutable secuencialmente y con
resultados reproducibles.
