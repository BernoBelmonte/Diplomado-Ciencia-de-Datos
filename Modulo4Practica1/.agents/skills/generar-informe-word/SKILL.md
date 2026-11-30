
---
name: generar-informe-word
description: Genera informes científicos en Microsoft Word (.docx) a partir de notebooks Jupyter, resultados experimentales, métricas y gráficas de proyectos de análisis de datos, Machine Learning y Deep Learning. Usar cuando se solicite documentar resultados, comparar experimentos o elaborar un informe de investigación.
---

# Generación de informes científicos en Word

## Objetivo

Elaborar documentos Word que presenten de manera
rigurosa y organizada los resultados de un proyecto
de investigación en ciencia de datos.

Utilizar exclusivamente resultados verificables
obtenidos de los archivos del proyecto.

## Herramientas

- Python
- python-docx
- pandas
- Matplotlib
- Jupyter Notebook

Utilizar el entorno uv establecido en AGENTS.md y ejecutar
los scripts con `uv run python ...` desde la raíz del proyecto.

Verificar que python-docx esté disponible antes
de generar documentos:

    uv run python -c "import docx; print('python-docx OK')"

No instalar bibliotecas sin autorización.

## Fuentes de información

Identificar y revisar los archivos relevantes:

- notebooks/*.ipynb
- resultados/graficas/
- data/
- Documentación metodológica del proyecto
- Archivos de métricas y resultados disponibles

Distinguir entre código existente, resultados
efectivamente calculados e interpretaciones.

No asumir que un notebook fue ejecutado
correctamente solo porque contiene código.

## Procedimiento

### 1. Recopilar información

Identificar:

- Objetivo de la investigación.
- Descripción del dataset.
- Número de registros y variables.
- Metodología de preprocesamiento.
- Arquitectura del modelo.
- Configuración del entrenamiento.
- Métricas de evaluación.
- Resultados experimentales.
- Limitaciones del estudio.

### 2. Validar resultados

Comprobar que las métricas y gráficas
correspondan a experimentos ejecutados.

No inventar valores ni conclusiones.

No ejecutar nuevos entrenamientos salvo
autorización expresa.

Si faltan resultados, señalarlo y
no presentar cifras no verificadas.

### 3. Estructura del documento

Generar las siguientes secciones:

1. Portada.
2. Resumen.
3. Introducción.
4. Objetivos.
5. Descripción del conjunto de datos.
6. Metodología.
7. Arquitectura del modelo.
8. Configuración del entrenamiento.
9. Resultados experimentales.
10. Análisis y discusión.
11. Conclusiones.
12. Limitaciones.
13. Referencias, cuando correspondan.

Adaptar las secciones al contenido disponible.
No incluir apartados vacíos o inventados.

### 4. Formato del documento

Utilizar un estilo académico:

- Página A4.
- Márgenes de 2.5 cm.
- Fuente Aptos o Calibri.
- Texto de 11 puntos.
- Títulos jerarquizados.
- Párrafos con alineación justificada.
- Interlineado de 1.15.
- Tablas con encabezados.
- Figuras con títulos o pies descriptivos.
- Numeración de tablas y figuras.
- Encabezados y pies de página cuando corresponda.

No utilizar diseños excesivamente decorativos.

### 5. Tablas y gráficos

Incluir tablas de métricas cuando estén disponibles.

Para redes neuronales considerar:

- Arquitectura de la red.
- Hiperparámetros.
- Pérdida de entrenamiento y validación.
- Accuracy.
- Precision.
- Recall.
- F1-score.
- ROC-AUC.
- Matriz de confusión.

No incluir métricas que no hayan sido calculadas.

Insertar las gráficas existentes del proyecto
con títulos descriptivos.

Si hace falta una gráfica, generarla únicamente
a partir de datos o resultados verificables.

### 6. Interpretación científica

Explicar los resultados utilizando lenguaje
formal y técnicamente preciso.

Distinguir:

- Observaciones.
- Interpretaciones.
- Hipótesis.
- Limitaciones.

No atribuir causalidad a simples correlaciones.

No afirmar que un modelo es superior
sin una comparación experimental válida.

Si los datos son sintéticos, indicarlo
explícitamente en el informe.

### 7. Generación del documento

Utilizar python-docx para crear el documento.

Guardar el archivo en:

resultados/informes/

Nombre sugerido:

informe_redes_neuronales.docx

No sobrescribir un informe existente
sin autorización.

### 8. Validación final

Comprobar:

- Que el archivo DOCX exista.
- Que el archivo pueda abrirse.
- Que las tablas estén completas.
- Que las figuras estén insertadas.
- Que las métricas correspondan a resultados reales.
- Que no existan secciones incompletas.
- Que las conclusiones estén fundamentadas.

Si existe una herramienta de renderizado,
revisar también la presentación visual.

## Entregable

Documento Word con resultados científicos
y una explicación breve de su contenido.

Informar los resultados que no pudieron
verificarse y cualquier limitación del informe.
