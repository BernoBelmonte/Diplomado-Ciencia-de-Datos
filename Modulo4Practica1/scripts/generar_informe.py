"""Genera el informe científico en Word a partir de los resultados verificados del proyecto.

Lee los registros JSON más recientes de los notebooks 01 a 04 en `resultados/` e inserta
las gráficas que esos registros declaran. Si los resultados dejan de respaldar alguna
afirmación cualitativa del texto, se detiene en lugar de generar un informe incoherente. No entrena modelos ni modifica notebooks o datos.

Uso (desde la raíz del repositorio):
    uv run python scripts/generar_informe.py [--sobrescribir]
"""

import json
import math
import sys
from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

RAIZ = Path(__file__).resolve().parent.parent
DIR_RESULTADOS = RAIZ / "resultados"
SALIDA = DIR_RESULTADOS / "informes" / "informe_conversion_marketing.docx"
FUENTE = "Calibri"
TITULO_CORTO = "Conversión de campañas de marketing con redes neuronales"


# --------------------------------------------------------------------------- utilidades
def cargar_registro(patron: str) -> dict:
    rutas = sorted(DIR_RESULTADOS.glob(patron))
    if not rutas:
        sys.exit(f"No se encontró ningún registro {patron} en resultados/. Ejecute antes el notebook.")
    return json.loads(rutas[-1].read_text(encoding="utf-8"))


def num(valor: float, decimales: int = 3) -> str:
    """Número con coma decimal (convención en español)."""
    return f"{valor:.{decimales}f}".replace(".", ",")


def pct(valor: float, decimales: int = 1) -> str:
    return f"{valor * 100:.{decimales}f}".replace(".", ",") + " %"


def entero(valor: int) -> str:
    return f"{valor:,}".replace(",", " ")


class Informe:
    def __init__(self):
        self.doc = Document()
        self.n_tabla = 0
        self.n_figura = 0
        self._configurar()

    # ---- formato general
    def _configurar(self):
        seccion = self.doc.sections[0]
        seccion.orientation = WD_ORIENT.PORTRAIT
        seccion.page_width, seccion.page_height = Cm(21), Cm(29.7)  # A4
        for lado in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
            setattr(seccion, lado, Cm(2.5))
        seccion.different_first_page_header_footer = True

        normal = self.doc.styles["Normal"]
        normal.font.name = FUENTE
        normal.font.size = Pt(11)
        normal.element.rPr.rFonts.set(qn("w:eastAsia"), FUENTE)
        normal.paragraph_format.line_spacing = 1.15
        normal.paragraph_format.space_after = Pt(6)

        for nivel, tamano in ((1, 15), (2, 12.5), (3, 11.5)):
            estilo = self.doc.styles[f"Heading {nivel}"]
            estilo.font.name = FUENTE
            estilo.font.size = Pt(tamano)
            estilo.font.bold = True
            estilo.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
            estilo.element.rPr.rFonts.set(qn("w:asciiTheme"), "")
            estilo.element.rPr.rFonts.set(qn("w:hAnsiTheme"), "")
            estilo.paragraph_format.space_before = Pt(14 if nivel == 1 else 10)
            estilo.paragraph_format.space_after = Pt(6)
            estilo.paragraph_format.keep_with_next = True

        cabecera = seccion.header.paragraphs[0]
        cabecera.text = TITULO_CORTO
        cabecera.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        cabecera.runs[0].font.size = Pt(9)
        cabecera.runs[0].font.color.rgb = RGBColor(0x59, 0x59, 0x59)

        pie = seccion.footer.paragraphs[0]
        pie.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self._campo(pie, "PAGE")

    @staticmethod
    def _campo(parrafo, instruccion: str):
        run = parrafo.add_run()
        run.font.size = Pt(9)
        for tipo, texto in (("begin", None), (None, instruccion), ("separate", None), ("end", None)):
            if tipo:
                elem = OxmlElement("w:fldChar")
                elem.set(qn("w:fldCharType"), tipo)
            else:
                elem = OxmlElement("w:instrText")
                elem.set(qn("xml:space"), "preserve")
                elem.text = texto
            run._r.append(elem)

    # ---- bloques de contenido
    def titulo(self, texto: str, nivel: int = 1):
        self.doc.add_heading(texto, level=nivel)

    def parrafo(self, texto: str, negrita_inicial: str | None = None):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if negrita_inicial:
            p.add_run(negrita_inicial).bold = True
        p.add_run(texto)
        return p

    def vinetas(self, elementos: list[str], numeradas: bool = False):
        for texto in elementos:
            p = self.doc.add_paragraph(style="List Number" if numeradas else "List Bullet")
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            if ": " in texto and texto.index(": ") < 60:
                cabeza, cuerpo = texto.split(": ", 1)
                p.add_run(cabeza + ": ").bold = True
                p.add_run(cuerpo)
            else:
                p.add_run(texto)

    def tabla(self, titulo: str, encabezados: list[str], filas: list[list[str]],
              anchos_cm: list[float] | None = None, nota: str | None = None):
        self.n_tabla += 1
        leyenda = self.doc.add_paragraph()
        leyenda.add_run(f"Tabla {self.n_tabla}. ").bold = True
        leyenda.add_run(titulo)
        leyenda.paragraph_format.keep_with_next = True
        leyenda.paragraph_format.space_after = Pt(3)
        for run in leyenda.runs:
            run.font.size = Pt(10)

        t = self.doc.add_table(rows=1, cols=len(encabezados))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for celda, texto in zip(t.rows[0].cells, encabezados):
            celda.text = ""
            run = celda.paragraphs[0].add_run(texto)
            run.bold = True
            run.font.size = Pt(9.5)
            sombreado = OxmlElement("w:shd")
            sombreado.set(qn("w:val"), "clear")
            sombreado.set(qn("w:fill"), "D9E2F3")
            celda._tc.get_or_add_tcPr().append(sombreado)
        # Repetir la fila de encabezado si la tabla cruza de página.
        trPr = t.rows[0]._tr.get_or_add_trPr()
        repetir = OxmlElement("w:tblHeader")
        repetir.set(qn("w:val"), "true")
        trPr.append(repetir)

        for fila in filas:
            celdas = t.add_row().cells
            for i, (celda, texto) in enumerate(zip(celdas, fila)):
                celda.text = ""
                parrafo = celda.paragraphs[0]
                run = parrafo.add_run(str(texto))
                run.font.size = Pt(9.5)
                if i > 0:
                    parrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for fila in t.rows:
            for celda in fila.cells:
                celda.paragraphs[0].paragraph_format.space_after = Pt(0)
                celda.paragraphs[0].paragraph_format.line_spacing = 1.0
        if anchos_cm:
            for fila in t.rows:
                for celda, ancho in zip(fila.cells, anchos_cm):
                    celda.width = Cm(ancho)
        if nota:
            p = self.doc.add_paragraph()
            run = p.add_run(nota)
            run.italic = True
            run.font.size = Pt(9)
        else:
            self.doc.add_paragraph().paragraph_format.space_after = Pt(0)

    def figura(self, ruta_relativa: str, titulo: str, ancho_cm: float = 16):
        ruta = RAIZ / ruta_relativa
        if not ruta.exists():
            sys.exit(f"Falta la gráfica {ruta_relativa}; no se genera un informe incompleto.")
        self.n_figura += 1
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(ruta), width=Cm(ancho_cm))
        leyenda = self.doc.add_paragraph()
        leyenda.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = leyenda.add_run(f"Figura {self.n_figura}. ")
        r.bold = True
        r.font.size = Pt(10)
        leyenda.add_run(titulo).font.size = Pt(10)

    def salto_pagina(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def grafica(registro: dict, sufijo: str) -> str:
    coincidencias = [g for g in registro["graficas"] if g.endswith(f"{sufijo}.png")]
    if len(coincidencias) != 1:
        sys.exit(f"No se encontró una única gráfica con sufijo {sufijo}.")
    return coincidencias[0]




def comprobar(condicion: bool, mensaje: str):
    """Detiene la generación si los resultados ya no respaldan una afirmación del texto."""
    if not condicion:
        sys.exit(f"Los resultados no respaldan el texto del informe: {mensaje}. Revise la redacción.")


def ic_de(r04: dict, modelo: str, metrica: str) -> dict:
    filas = [f for f in r04["metricas_prueba_ic95"] if f["modelo"] == modelo and f["métrica"] == metrica]
    if len(filas) != 1:
        sys.exit(f"No se encontró el intervalo de {metrica} para {modelo}.")
    return filas[0]


def dif_de(r04: dict, comparacion: str, metrica: str) -> dict:
    filas = [f for f in r04["diferencias_pareadas"] if f["comparación"] == comparacion and f["métrica"] == metrica]
    if len(filas) != 1:
        sys.exit(f"No se encontró la diferencia {comparacion} en {metrica}.")
    return filas[0]


def con_ic(d: dict, decimales: int = 3, signo: bool = False) -> str:
    v = d.get("estimación", d.get("diferencia"))
    f = (lambda x: ("+" if x > 0 else "") + num(x, decimales)) if signo else (lambda x: num(x, decimales))
    return f"{f(v)} [{f(d['ic95_inf'])}; {f(d['ic95_sup'])}]"


# --------------------------------------------------------------------------- informe
def main():
    if SALIDA.exists() and "--sobrescribir" not in sys.argv:
        sys.exit(f"{SALIDA.relative_to(RAIZ)} ya existe. Use --sobrescribir solo con autorización.")

    r01 = cargar_registro("01_exploracion_*_registro.json")
    r02 = cargar_registro("02_red_neuronal_mlp_*_registro.json")
    r03 = cargar_registro("03_experimentacion_mlp_*_registro.json")
    r04 = cargar_registro("04_comparacion_resultados_*_registro.json")
    comprobar(r01["dataset"]["sha256"] == r02["dataset"]["sha256"] == r03["dataset"]["sha256"] == r04["dataset_sha256"],
              "los registros corresponden a versiones distintas del CSV")

    # ---- datos de la exploración
    ds, obj, cal, coh = r01["dataset"], r01["objetivo"], r01["calidad"], r01["coherencia"]
    sp, cv = r01["asociacion_numericas_spearman"], r01["asociacion_categoricas_v_cramer"]
    tasa = obj["tasa_positivos"]
    sp_orden = sorted(sp.items(), key=lambda kv: abs(kv[1]), reverse=True)
    cv_orden = sorted(cv.items(), key=lambda kv: kv[1], reverse=True)
    incoh_recencia = coh["compras = 0 y última compra hace ≤ 180 días"]
    incoh_interacc = coh["interacciones previas > campañas previas"]

    # ---- notebook 02
    cfg2, part = r02["configuracion"], r02["particiones"]
    h2 = r02["historial"]
    epoca_min = h2["época"][min(range(len(h2["val_loss"])), key=h2["val_loss"].__getitem__)]
    m2v, m2p, m2p05 = r02["metricas_validacion"], r02["metricas_prueba"], r02["metricas_prueba_umbral_05"]
    comprobar(epoca_min < cfg2["epocas"] / 2, "el mínimo de la pérdida de validación ya no es temprano")
    comprobar(m2p["MLP"]["roc_auc"] < m2p["Regresión logística"]["roc_auc"], "la MLP inicial ya no queda por debajo de la logística")

    # ---- notebook 03
    res3, confs = r03["resumen_validacion"], r03["configuraciones"]
    sel, lr_sel = r03["configuracion_seleccionada"], r03["regresion_logistica_seleccionada"]
    lr3v = r03["regresion_logistica_validacion"][lr_sel]
    m3p = r03["metricas_prueba"]
    indiv = r03["metricas_prueba_redes_individuales"]
    roc_ind = [v["roc_auc"] for v in indiv.values()]
    comprobar(res3["B"]["brecha_roc_auc"] < res3["A"]["brecha_roc_auc"] / 2, "la parada temprana ya no reduce el sobreajuste")
    comprobar(res3["D"]["pr_auc_val"] < res3["C"]["pr_auc_val"], "los pesos de clase ya no empeoran la PR-AUC")
    comprobar(all(v["pr_auc_val"] < lr3v["pr_auc_val"] for v in res3.values()),
              "alguna configuración supera en promedio a la logística en validación")

    # ---- notebook 04
    MF, LR, MI = "MLP final (03, F)", "LR + log1p", "MLP inicial (02)"
    d_roc = dif_de(r04, f"{MF} − {LR}", "roc_auc")
    d_pr = dif_de(r04, f"{MF} − {LR}", "pr_auc")
    d_mf_mi = {m: dif_de(r04, f"{MF} − {MI}", m) for m in ("roc_auc", "pr_auc", "brier")}
    comprobar(d_roc["ic95_sup"] < 0, "la ventaja de la logística en ROC-AUC ya no es significativa")
    comprobar(d_pr["incluye_0"], "la diferencia en PR-AUC ya no incluye el 0")
    comprobar(all(not d["incluye_0"] for d in d_mf_mi.values()), "la mejora de la MLP final sobre la inicial ya no es significativa")
    otras = [dif_de(r04, f"{MF} − {LR}", m) for m in ("brier", "f1", "tasa_top10", "tasa_top20")]
    comprobar(all(d["incluye_0"] for d in otras), "alguna otra métrica muestra una diferencia significativa")
    gan, tb = r04["ganancia_acumulada"], r04["tasa_base_prueba"]
    top10 = {m: ic_de(r04, m, "tasa_top10")["estimación"] for m in (MF, LR)}
    top20 = {m: ic_de(r04, m, "tasa_top20")["estimación"] for m in (MF, LR)}

    inf = Informe()

    # ================================================================ portada
    for _ in range(6):
        inf.doc.add_paragraph()
    p = inf.doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Predicción de la conversión de campañas de marketing mediante redes neuronales multicapa")
    r.bold, r.font.size, r.font.color.rgb = True, Pt(22), RGBColor(0x1F, 0x3A, 0x5F)
    p = inf.doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Informe de resultados experimentales")
    r.font.size = Pt(14)
    for _ in range(4):
        inf.doc.add_paragraph()
    for texto in ("Proyecto Modulo4Practica1 — Redes neuronales con TensorFlow/Keras",
                  f"Fecha: {date.today().strftime('%d/%m/%Y')}",
                  "Datos sintéticos utilizados con fines educativos e investigativos"):
        p = inf.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run(texto).font.size = Pt(11)
    inf.salto_pagina()

    # ================================================================ resumen
    inf.titulo("Resumen")
    inf.parrafo(
        f"Se estudia la predicción de la variable binaria conversion_campania (1 = el cliente convierte tras la "
        f"campaña) en un conjunto de datos sintético de {entero(ds['filas'])} clientes con {ds['columnas'] - 2} "
        f"predictores. El análisis exploratorio mostró datos completos, una tasa de conversión del {pct(tasa)} y "
        f"asociaciones individuales débiles con la variable objetivo; la mayor corresponde al segmento del cliente "
        f"(V de Cramér = {num(cv['segmento_cliente'], 3)}). Una primera red multicapa 16-8-1 entrenada 30 épocas "
        f"sobreajustó a partir de la época {epoca_min} y obtuvo en prueba una ROC-AUC de {num(m2p['MLP']['roc_auc'])}, "
        f"inferior a la de una regresión logística ({num(m2p['Regresión logística']['roc_auc'])}). Se evaluaron "
        f"después seis configuraciones con cinco semillas cada una; la parada temprana y la regularización "
        f"corrigieron el sobreajuste, y la red final (64-32-1 con Dropout y L2, promediada sobre cinco semillas) "
        f"alcanzó en prueba una ROC-AUC de {num(m3p['MLP final']['roc_auc'])} y una PR-AUC de "
        f"{num(m3p['MLP final']['pr_auc'])}. Un análisis bootstrap pareado mostró que esta red no supera a la "
        f"regresión logística con transformación logarítmica: la logística obtiene una ROC-AUC mayor "
        f"(diferencia {con_ic(d_roc, signo=True)}) y no hay diferencias apreciables en PR-AUC, calibración ni F1. "
        f"Se concluye que, para estos datos, el modelo lineal es preferible por parsimonia y que la capacidad "
        f"predictiva alcanzable es modesta: contactar al 10 % de clientes mejor puntuados multiplica la tasa de "
        f"conversión por aproximadamente {num(top10[LR] / tb, 1)}."
    )
    inf.parrafo("Palabras clave: redes neuronales multicapa, clasificación binaria, desbalance de clases, "
                "regularización, bootstrap, marketing.", negrita_inicial=None)

    # ================================================================ introducción
    inf.titulo("1. Introducción")
    inf.parrafo(
        "Estimar qué clientes tienen mayor probabilidad de responder a una campaña permite concentrar los "
        "contactos donde su efecto esperado es mayor. Las redes neuronales multicapa (MLP) pueden aproximar "
        "relaciones no lineales entre las características del cliente y la respuesta, pero en datos tabulares de "
        "tamaño moderado su ventaja frente a modelos lineales no está garantizada y deben compararse con un "
        "modelo de referencia sencillo bajo las mismas condiciones."
    )
    inf.parrafo(
        "Este informe documenta un estudio experimental y didáctico, organizado en etapas: exploración de los "
        "datos, preprocesamiento, construcción y entrenamiento de una primera MLP, experimentación con "
        "arquitecturas e hiperparámetros, y comparación final con estimación de la incertidumbre. Todas las cifras "
        "proceden de los registros generados por los notebooks del proyecto."
    )

    inf.titulo("2. Objetivos")
    inf.vinetas([
        "Objetivo general: desarrollar y evaluar una red neuronal multicapa que estime la probabilidad de "
        "conversión de un cliente tras una campaña de marketing.",
        "Caracterizar el conjunto de datos y su relación con la variable objetivo.",
        "Entrenar una MLP con TensorFlow/Keras evitando fugas de información y compararla con una regresión logística.",
        "Evaluar el efecto de la parada temprana, la transformación logarítmica, los pesos de clase, la "
        "regularización y la anchura de la red.",
        "Cuantificar la incertidumbre de las métricas finales y determinar si las diferencias entre modelos son "
        "atribuibles al azar del muestreo.",
    ])

    # ================================================================ datos
    inf.titulo("3. Descripción del conjunto de datos")
    inf.parrafo(
        f"El archivo data/marketing_conversion_practica.csv contiene {entero(ds['filas'])} registros y "
        f"{ds['columnas']} columnas: un identificador (id_cliente), la variable objetivo y {ds['columnas'] - 2} "
        f"predictores. No presenta valores nulos ({cal['nulos_totales']}), filas duplicadas "
        f"({cal['filas_duplicadas']}) ni identificadores repetidos, de modo que cada fila corresponde a un cliente "
        f"distinto. Los datos son sintéticos."
    )
    inf.tabla(
        "Variables del conjunto de datos.",
        ["Grupo", "Variables", "Tipo"],
        [
            ["Identificador", "id_cliente (excluida del modelado)", "Entero"],
            ["Perfil del cliente", "edad, departamento, ingreso_mensual_bs, segmento_cliente, antiguedad_cliente_meses",
             "Numéricas y categóricas"],
            ["Comportamiento", "compras_ultimos_6m, gasto_ultimos_6m_bs, dias_desde_ultima_compra, visitas_web_ultimos_30d",
             "Numéricas"],
            ["Historial de contacto", "interacciones_previas, campanias_previas_recibidas", "Numéricas"],
            ["Diseño de la campaña", "canal_campania, categoria_interes, descuento_ofrecido_pct, costo_contacto_bs",
             "Categóricas y numéricas"],
            ["Objetivo", "conversion_campania (1 = convierte)", "Binaria"],
        ],
        anchos_cm=[3.5, 9.5, 3.5],
    )
    inf.parrafo(
        f"Convierte el {pct(tasa)} de los clientes ({entero(obj['conteo']['1'])} frente a "
        f"{entero(obj['conteo']['0'])}). El desbalance hace engañosa la exactitud (accuracy): un clasificador que "
        f"predijera siempre «no convierte» acertaría el {pct(1 - tasa)} de los casos.",
        negrita_inicial="Variable objetivo. ",
    )
    inf.parrafo(
        f"Se detectaron dos inconsistencias que se documentaron sin corregir: {entero(incoh_recencia)} clientes "
        f"({pct(incoh_recencia / ds['filas'])}) declaran cero compras en seis meses pero una última compra "
        f"dentro de los últimos 180 días, y en {entero(incoh_interacc)} filas ({pct(incoh_interacc / ds['filas'])}) "
        f"las interacciones previas superan a las campañas previas recibidas. Sin diccionario de datos no es "
        f"posible determinar la definición correcta de estas variables.",
        negrita_inicial="Coherencia. ",
    )

    inf.titulo("3.1 Asociaciones con la variable objetivo", 2)
    inf.parrafo(
        f"Ninguna variable numérica alcanza una correlación de Spearman superior a "
        f"{num(math.ceil(abs(sp_orden[0][1]) * 100) / 100, 2)} en valor absoluto con la conversión. Las más asociadas son {sp_orden[0][0]} "
        f"({num(sp_orden[0][1])}), {sp_orden[1][0]} ({num(sp_orden[1][1])}), {sp_orden[2][0]} "
        f"({num(sp_orden[2][1])}) y {sp_orden[3][0]} ({num(sp_orden[3][1])}). Entre las categóricas destaca "
        f"{cv_orden[0][0]} (V de Cramér = {num(cv_orden[0][1])}), mientras que {cv_orden[-2][0]} y "
        f"{cv_orden[-1][0]} apenas se asocian con la conversión (V < 0,03). Las relaciones observadas por "
        f"intervalos son monótonas: la tasa de conversión crece con las compras, el gasto, las visitas web y el "
        f"descuento, y decrece con los días transcurridos desde la última compra."
    )
    inf.figura(grafica(r01, "conversion_por_categoria"),
               "Tasa de conversión por categoría con intervalo de Wilson al 95 % (la línea discontinua indica la tasa global).")
    inf.figura(grafica(r01, "conversion_por_intervalos"),
               "Tasa de conversión por intervalos de variables de comportamiento y de campaña.")

    # ================================================================ metodología
    inf.titulo("4. Metodología")
    inf.parrafo(
        f"El conjunto se dividió de forma aleatoria y estratificada por la variable objetivo en entrenamiento "
        f"(70 %), validación (15 %) y prueba (15 %), con semilla {cfg2['semilla']}. No se dispone de fechas, por "
        f"lo que no fue posible una partición cronológica; al existir una fila por cliente, ningún cliente aparece "
        f"en más de un conjunto.",
        negrita_inicial="Partición. ",
    )
    inf.tabla(
        "Particiones utilizadas en todos los experimentos.",
        ["Conjunto", "Clientes", "Conversiones", "Tasa", "Uso"],
        [
            ["Entrenamiento", entero(part["entrenamiento"]["filas"]), entero(part["entrenamiento"]["positivos"]),
             pct(part["entrenamiento"]["tasa_conversion"]), "Ajuste de pesos y transformaciones"],
            ["Validación", entero(part["validacion"]["filas"]), entero(part["validacion"]["positivos"]),
             pct(part["validacion"]["tasa_conversion"]), "Parada temprana, selección y umbral"],
            ["Prueba", entero(part["prueba"]["filas"]), entero(part["prueba"]["positivos"]),
             pct(part["prueba"]["tasa_conversion"]), "Evaluación final única"],
        ],
        anchos_cm=[2.8, 2.2, 2.6, 1.8, 6.6],
    )
    inf.parrafo(
        "Las variables numéricas se estandarizaron y las categóricas se codificaron con one-hot, ajustando ambas "
        f"transformaciones solo con el conjunto de entrenamiento ({r02['preprocesamiento']['n_variables']} "
        "variables de entrada). En una variante se aplicó log(1 + x) al ingreso y al gasto antes de estandarizar.",
        negrita_inicial="Preprocesamiento. ",
    )
    inf.parrafo(
        "Se calcularon accuracy, precision, recall, F1, ROC-AUC, PR-AUC (average precision) y el Brier score, que "
        "evalúa la calidad de las probabilidades. Las métricas dependientes de un umbral usan el umbral que "
        "maximiza F1 en validación, al no disponer de costos y beneficios de la campaña. El conjunto de prueba no "
        "intervino en ninguna decisión.",
        negrita_inicial="Evaluación. ",
    )
    inf.parrafo(
        f"Para la comparación final se generaron {r04['bootstrap']['remuestras']} remuestras bootstrap del "
        f"conjunto de prueba, evaluando todos los modelos sobre los mismos clientes en cada remuestra (comparación "
        f"pareada); los intervalos de confianza al 95 % son los percentiles 2,5 y 97,5.",
        negrita_inicial="Incertidumbre. ",
    )
    inf.parrafo(
        f"Se fijaron semillas y se activó el determinismo de operaciones de TensorFlow. Los entrenamientos se "
        f"ejecutaron en {r02['dispositivo']} con TensorFlow {r02['versiones']['tensorflow']} y Keras "
        f"{r02['versiones']['keras']}; repetir el notebook 02 produjo métricas idénticas.",
        negrita_inicial="Reproducibilidad. ",
    )

    # ================================================================ arquitectura y entrenamiento
    inf.titulo("5. Arquitectura del modelo y configuración del entrenamiento")
    inf.parrafo(
        f"La red inicial es un modelo Sequential con dos capas ocultas densas de 16 y 8 neuronas con activación "
        f"ReLU y una neurona de salida con activación sigmoide, que produce una puntuación entre 0 y 1. Tiene "
        f"{r02['parametros_entrenables']} parámetros entrenables. Se entrenó minimizando la entropía cruzada "
        f"binaria mediante retropropagación y el optimizador Adam."
    )
    inf.tabla(
        "Hiperparámetros de la red inicial (notebook 02).",
        ["Hiperparámetro", "Valor"],
        [
            ["Arquitectura", "Dense(16, ReLU) → Dense(8, ReLU) → Dense(1, sigmoide)"],
            ["Parámetros entrenables", str(r02["parametros_entrenables"])],
            ["Optimizador / tasa de aprendizaje", f"{cfg2['optimizador']} / {num(cfg2['tasa_aprendizaje'], 3)}"],
            ["Función de pérdida", "Entropía cruzada binaria"],
            ["Épocas / tamaño de lote", f"{cfg2['epocas']} / {cfg2['tamano_lote']}"],
            ["Semilla", str(cfg2["semilla"])],
        ],
        anchos_cm=[6, 10],
    )
    inf.parrafo("En la etapa de experimentación se evaluaron seis configuraciones, cada una con las semillas "
                f"{', '.join(map(str, r03['comun']['semillas']))}:")
    inf.tabla(
        "Configuraciones evaluadas en la experimentación (notebook 03).",
        ["Config.", "Descripción", "Parámetros"],
        [[c, confs[c]["descripcion"], entero(res3[c]["parametros"])] for c in confs],
        anchos_cm=[1.8, 11.2, 3],
        nota=f"Parada temprana: paciencia {r03['comun']['paciencia']} sobre la pérdida de validación, máximo "
             f"{r03['comun']['max_epocas']} épocas y restauración de los mejores pesos. Pesos de clase: "
             f"{num(r03['comun']['pesos_clase']['0'], 3)} (no convierte) y {num(r03['comun']['pesos_clase']['1'], 3)} (convierte).",
    )

    # ================================================================ resultados
    inf.titulo("6. Resultados experimentales")
    inf.titulo("6.1 Red inicial", 2)
    inf.parrafo(
        f"La pérdida de entrenamiento descendió durante las {cfg2['epocas']} épocas, mientras que la de "
        f"validación alcanzó su mínimo ({num(min(h2['val_loss']), 4)}) en la época {epoca_min} y aumentó después "
        f"hasta {num(h2['val_loss'][-1], 4)}, lo que indica sobreajuste. Con el umbral de 0,5 la red apenas "
        f"identificó conversiones (recall en prueba de {pct(m2p05['MLP']['recall'])}) pese a una accuracy de "
        f"{num(m2p05['MLP']['accuracy'])}."
    )
    inf.figura(grafica(r02, "curvas_aprendizaje"), "Curvas de aprendizaje de la red inicial 16-8-1.")
    filas = []
    for nombre, clave in (("MLP 16-8-1", "MLP"), ("Regresión logística", "Regresión logística")):
        for conj, d in (("Validación", m2v), ("Prueba", m2p)):
            v = d[clave]
            filas.append([nombre, conj, num(v["umbral"]), num(v["accuracy"]), num(v["precision"]), num(v["recall"]),
                          num(v["f1"]), num(v["roc_auc"]), num(v["pr_auc"]), num(v["brier"], 4)])
    inf.tabla(
        "Métricas de la red inicial y de la regresión logística (umbral elegido en validación).",
        ["Modelo", "Conjunto", "Umbral", "Acc.", "Prec.", "Recall", "F1", "ROC-AUC", "PR-AUC", "Brier"],
        filas, anchos_cm=[3.0, 1.9, 1.3, 1.2, 1.2, 1.3, 1.2, 1.6, 1.6, 1.4],
    )

    inf.titulo("6.2 Experimentación", 2)
    filas = [[c, f"{num(v['pr_auc_val'])} ± {num(v['pr_auc_val_sd'])}", f"{num(v['roc_auc_val'])} ± {num(v['roc_auc_val_sd'])}",
              num(v["brecha_roc_auc"]), num(v["mejor_epoca_media"], 1), num(v["brier_val"], 4)] for c, v in res3.items()]
    filas.append([lr_sel, num(lr3v["pr_auc_val"]), num(lr3v["roc_auc_val"]), "—", "—", num(lr3v["brier_val"], 4)])
    inf.tabla(
        "Resultados en validación: media ± desviación estándar de cinco semillas.",
        ["Config.", "PR-AUC", "ROC-AUC", "Brecha ROC-AUC entr.–val.", "Mejor época media", "Brier"],
        filas, anchos_cm=[2.4, 2.9, 2.9, 3.0, 2.6, 2.2],
    )
    inf.parrafo(
        f"La parada temprana fue el cambio más eficaz: redujo la brecha entre entrenamiento y validación de "
        f"{num(res3['A']['brecha_roc_auc'])} a {num(res3['B']['brecha_roc_auc'])} y elevó la ROC-AUC media de "
        f"{num(res3['A']['roc_auc_val'])} a {num(res3['B']['roc_auc_val'])}. La transformación logarítmica no mejoró "
        f"la red y los pesos de clase la empeoraron (PR-AUC {num(res3['D']['pr_auc_val'])} y Brier "
        f"{num(res3['D']['brier_val'], 3)}, por el desplazamiento de las probabilidades). La regularización (E y F) "
        f"permitió entrenar más épocas sin sobreajustar. Se seleccionó la configuración {sel} por su mayor PR-AUC "
        f"media ({num(res3[sel]['pr_auc_val'])}), aunque la diferencia con E es menor que la variación entre semillas. "
        f"Ninguna configuración alcanzó en promedio a la regresión logística ({lr_sel}) en validación."
    )
    inf.figura(grafica(r03, "comparacion_validacion"),
               "PR-AUC y ROC-AUC en validación por configuración (puntos: semillas; rombos: media ± desviación).")
    inf.parrafo(
        f"El modelo final promedia las probabilidades de las cinco redes de la configuración {sel}. Evaluadas por "
        f"separado en prueba, esas redes obtuvieron ROC-AUC entre {num(min(roc_ind))} y {num(max(roc_ind))}, lo que "
        f"indica que, con regularización, el resultado apenas depende de la semilla."
    )

    inf.titulo("6.3 Evaluación final y comparación con incertidumbre", 2)
    filas = []
    for m in (MI, MF, LR):
        filas.append([m] + [con_ic(ic_de(r04, m, met)) for met in ("roc_auc", "pr_auc", "f1")]
                     + [con_ic(ic_de(r04, m, "brier"), 4)])
    inf.tabla(
        "Métricas en prueba con intervalo de confianza bootstrap al 95 %.",
        ["Modelo", "ROC-AUC", "PR-AUC", "F1", "Brier"],
        filas, anchos_cm=[3.4, 3.2, 3.2, 3.2, 3.5],
        nota=f"Tasa base de conversión en prueba: {num(tb)} (referencia de la PR-AUC de un modelo sin información).",
    )
    inf.figura(grafica(r04, "intervalos_confianza"), "Métricas en prueba con intervalos de confianza bootstrap al 95 %.")
    nombres_met = {"roc_auc": "ROC-AUC", "pr_auc": "PR-AUC", "brier": "Brier", "f1": "F1",
                   "tasa_top10": "Tasa en el top 10 %", "tasa_top20": "Tasa en el top 20 %"}
    filas = []
    for met in nombres_met:
        d = dif_de(r04, f"{MF} − {LR}", met)
        filas.append([nombres_met[met], con_ic(d, 4 if met == "brier" else 3, signo=True),
                      pct(d["prop_primero_mejor"]), "No" if d["incluye_0"] else "Sí"])
    inf.tabla(
        f"Diferencias pareadas {MF} − {LR} en prueba.",
        ["Métrica", "Diferencia [IC95]", "Remuestras en que gana la MLP", "Diferencia significativa"],
        filas, anchos_cm=[3.6, 5.0, 4.0, 3.6],
        nota="En el Brier, ganar significa obtener un valor menor. No se aplicó corrección por comparaciones múltiples.",
    )
    inf.parrafo(
        f"Frente a la red inicial, la red final mejora la ROC-AUC en {con_ic(d_mf_mi['roc_auc'], signo=True)} y la "
        f"PR-AUC en {con_ic(d_mf_mi['pr_auc'], signo=True)}, con intervalos que excluyen el 0. Frente a la regresión "
        f"logística, la única diferencia significativa es la ROC-AUC, a favor de la logística "
        f"({con_ic(d_roc, signo=True)}); la ventaja de la red en PR-AUC ({con_ic(d_pr, signo=True)}) no es "
        f"concluyente, y no hay diferencias apreciables en calibración, F1 ni tasa de conversión entre los clientes "
        f"mejor puntuados."
    )
    inf.figura(grafica(r04, "ganancia_acumulada"),
               "Curva de ganancia acumulada en prueba: proporción de conversiones capturadas según la proporción de clientes contactados.")
    inf.tabla(
        "Proporción de conversiones capturadas según la proporción de clientes contactados (prueba).",
        ["Modelo", "10 %", "20 %", "30 %", "50 %"],
        [[m] + [pct(gan[m][k]) for k in ("10 %", "20 %", "30 %", "50 %")] for m in (MI, MF, LR)],
        anchos_cm=[4.4, 2.9, 2.9, 2.9, 2.9],
    )

    # ================================================================ discusión
    inf.titulo("7. Análisis y discusión")
    inf.parrafo(
        "Los resultados muestran que el principal obstáculo de la red no fue su capacidad sino el sobreajuste: con "
        "una señal débil, incluso una red de pocos cientos de parámetros memoriza particularidades del conjunto de "
        "entrenamiento en pocas épocas. Controlarlo mediante parada temprana y regularización mejoró la red de "
        "forma estadísticamente apreciable, mientras que aumentar su anchura no aportó una mejora clara.",
        negrita_inicial="Observación. ",
    )
    inf.parrafo(
        "Que una regresión logística iguale o supere a la red sugiere que la relación entre los predictores y la "
        "conversión es aproximadamente aditiva y monótona en la escala logística, coherente con las relaciones "
        "observadas en la exploración. En ese escenario las capas ocultas no encuentran interacciones o no "
        "linealidades que compensen su mayor varianza.",
        negrita_inicial="Interpretación. ",
    )
    inf.parrafo(
        f"Desde el punto de vista de una campaña, contactar al 10 % de clientes mejor puntuados produce una tasa "
        f"de conversión de alrededor del {pct(top10[LR])} frente al {pct(tb)} de un contacto al azar, y contactar "
        f"al 20 % captura cerca de un tercio de las conversiones ({pct(gan[LR]['20 %'])} con la logística). La "
        f"utilidad es real para priorizar contactos, pero la discriminación (ROC-AUC ≈ "
        f"{num(m3p[lr_sel]['roc_auc'], 2)}) es insuficiente para predicciones individuales fiables.",
        negrita_inicial="Implicación práctica. ",
    )
    inf.parrafo(
        "Es posible que otras variables no disponibles en el conjunto de datos (por ejemplo, el contenido de la "
        "campaña o el momento del contacto) expliquen buena parte de la variabilidad no capturada. Esta hipótesis "
        "no puede comprobarse con los datos actuales.",
        negrita_inicial="Hipótesis. ",
    )
    inf.parrafo(
        "Las asociaciones observadas, en particular la del descuento ofrecido, no permiten atribuir efectos "
        "causales: el descuento pudo asignarse en función del perfil del cliente.",
        negrita_inicial="Causalidad. ",
    )

    # ================================================================ conclusiones y limitaciones
    inf.titulo("8. Conclusiones")
    inf.vinetas([
        f"El conjunto de datos es completo y presenta un desbalance moderado ({pct(tasa)} de conversiones) y "
        f"asociaciones individuales débiles con la variable objetivo.",
        f"La primera MLP sobreajustó a partir de la época {epoca_min}; la parada temprana y la regularización "
        f"corrigieron el problema y elevaron la ROC-AUC en prueba de {num(m2p['MLP']['roc_auc'])} a "
        f"{num(m3p['MLP final']['roc_auc'])}.",
        f"La MLP final no supera a la regresión logística: es equivalente en PR-AUC, calibración y F1, y "
        f"significativamente inferior en ROC-AUC.",
        "Para este problema se recomienda la regresión logística con transformación logarítmica, por su "
        "rendimiento equivalente o superior, su simplicidad y su interpretabilidad.",
        "El uso de un modelo de referencia, varias semillas, decisiones tomadas solo con validación e intervalos "
        "bootstrap fue determinante para no sobrestimar el valor de la red neuronal.",
    ], numeradas=True)

    inf.titulo("9. Limitaciones")
    inf.vinetas([
        "Datos sintéticos: los resultados tienen valor didáctico y no deben extrapolarse a decisiones comerciales reales.",
        "Ausencia de fechas: no fue posible una validación temporal, y no puede verificarse que las variables de "
        "comportamiento se midieran antes de la campaña.",
        "Inconsistencias no resueltas entre compras y recencia, y entre interacciones y campañas previas.",
        "Una única partición de prueba (336 conversiones); el bootstrap no recoge la variabilidad del entrenamiento "
        "y no se corrigió por comparaciones múltiples.",
        "Umbral elegido por F1 a falta de costos y beneficios reales de la campaña.",
        "Exploración limitada a seis configuraciones; no se ajustaron la tasa de aprendizaje ni el tamaño de lote.",
        "El determinismo se garantizó en el entorno utilizado, pero otro hardware o versión de las bibliotecas "
        "podría producir pequeñas diferencias numéricas.",
    ])

    inf.titulo("Referencias")
    for ref in (
        "Efron, B. y Tibshirani, R. J. (1993). An Introduction to the Bootstrap. Chapman & Hall.",
        "Goodfellow, I., Bengio, Y. y Courville, A. (2016). Deep Learning. MIT Press.",
        "Kingma, D. P. y Ba, J. (2015). Adam: A method for stochastic optimization. International Conference on "
        "Learning Representations (ICLR).",
        "Saito, T. y Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when "
        "evaluating binary classifiers on imbalanced datasets. PLOS ONE, 10(3), e0118432.",
        "Srivastava, N., Hinton, G., Krizhevsky, A., Sutskever, I. y Salakhutdinov, R. (2014). Dropout: A simple "
        "way to prevent neural networks from overfitting. Journal of Machine Learning Research, 15, 1929–1958.",
    ):
        p = inf.parrafo(ref)
        p.paragraph_format.left_indent = Cm(0.8)
        p.paragraph_format.first_line_indent = Cm(-0.8)

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    inf.doc.save(SALIDA)
    print(f"Informe guardado: {SALIDA.relative_to(RAIZ)} ({inf.n_tabla} tablas, {inf.n_figura} figuras)")


if __name__ == "__main__":
    main()
