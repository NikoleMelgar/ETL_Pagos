# ============================================================
# pages/Procesar.py
# ============================================================

import sys
import json
import hashlib
from pathlib import Path
from io import BytesIO
from datetime import datetime

import streamlit as st
import pandas as pd

from openpyxl.styles import (
    Font,
    PatternFill,
    Alignment,
    Border,
    Side,
)
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import FormulaRule


# ============================================================
# RUTA DEL PROYECTO
# ============================================================

ROOT_DIR = Path(__file__).resolve().parent.parent

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


# ============================================================
# HISTORIAL
# ============================================================

HISTORIAL_DIR = ROOT_DIR / "historial"
HISTORIAL_JSON = ROOT_DIR / "historial.json"

HISTORIAL_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


# ============================================================
# PIPELINE
# ============================================================

from etl.pipeline import ejecutar_etl


# ============================================================
# CONFIGURACIÓN STREAMLIT
# ============================================================

st.set_page_config(
    page_title="Procesar conciliación",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ============================================================
# ESTILOS
# ============================================================

st.markdown(
    """
    <style>

    /* ======================================================
       CONTENEDOR GENERAL
       ====================================================== */

    .block-container {
        max-width: 1400px;
        padding-top: 1.2rem;
        padding-bottom: 3rem;
        padding-left: 1rem;
        padding-right: 1rem;
    }


    /* ======================================================
       TITULOS
       ====================================================== */

    .titulo-principal {
        font-size: 2.35rem;
        font-weight: 800;
        line-height: 1.15;
        letter-spacing: -0.02em;
        margin: 0 0 0.35rem 0;

        color: #0f172a !important;

        width: 100%;
        max-width: 100%;
        overflow: visible !important;
        white-space: normal !important;
        word-break: normal !important;
        overflow-wrap: normal !important;
    }

    .subtitulo-principal {
        color: #64748b !important;
        font-size: 1rem;
        line-height: 1.55;
        margin-bottom: 1.5rem;

        width: 100%;
        max-width: 100%;
        overflow: visible !important;
        white-space: normal !important;
    }

    .seccion-titulo {
        font-size: 1.35rem;
        font-weight: 750;
        margin-top: 0.5rem;
        margin-bottom: 0.15rem;
        line-height: 1.3;

        color: #0f172a !important;

        width: 100%;
        max-width: 100%;
        overflow: visible !important;
        white-space: normal !important;
        word-break: normal !important;
    }

    .seccion-descripcion {
        color: #64748b !important;
        font-size: 0.88rem;
        line-height: 1.45;
        margin-bottom: 0.9rem;

        width: 100%;
        max-width: 100%;
        overflow: visible !important;
        white-space: normal !important;
    }


    /* ======================================================
       SUBTITULOS NATIVOS DE STREAMLIT
       ====================================================== */

    h1,
    h2,
    h3 {
        color: #0f172a !important;
        overflow: visible !important;
        white-space: normal !important;
        word-break: normal !important;
    }


    /* ======================================================
       TARJETAS
       ====================================================== */

    .tarjeta {
        border: 1px solid #e5e7eb;
        border-radius: 16px;
        padding: 1rem;
        background: #ffffff;
        margin-bottom: 1rem;
    }


    /* ======================================================
       KPI
       ====================================================== */

    [data-testid="stMetric"] {
        border: 1px solid #e5e7eb;
        border-radius: 14px;
        padding: 0.85rem 0.9rem;
        background: #ffffff;
        min-height: 95px;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);

        overflow: visible !important;
    }

    [data-testid="stMetricLabel"] {
        font-size: 0.82rem;
        font-weight: 600;

        color: #475569 !important;

        overflow: visible !important;
        white-space: normal !important;
        word-break: normal !important;
    }

    [data-testid="stMetricValue"] {
        font-size: 1.45rem;
        font-weight: 750;

        color: #0f172a !important;

        overflow: visible !important;
        white-space: normal !important;
    }


    /* ======================================================
       FILE UPLOADER
       ====================================================== */

    [data-testid="stFileUploader"] {
        width: 100%;
    }

    [data-testid="stFileUploaderDropzone"] {
        border-radius: 14px;
        padding: 1rem;
        border: 1px dashed #cbd5e1;
    }


    /* ======================================================
       BOTONES
       ====================================================== */

    .stButton > button,
    .stDownloadButton > button {
        min-height: 2.8rem;
        border-radius: 10px;
        font-weight: 650;
    }


    /* ======================================================
       TABLAS
       ====================================================== */

    [data-testid="stDataFrame"] {
        width: 100%;
    }


    /* ======================================================
       TABS
       ====================================================== */

    [data-baseweb="tab-list"] {
        gap: 0.25rem;
    }

    button[data-baseweb="tab"] {
        font-weight: 650;
    }


    /* ======================================================
       ESTADOS
       ====================================================== */

    .estado-ok {
        background: #f0fdf4;
        border: 1px solid #bbf7d0;
        border-radius: 14px;
        padding: 1rem 1.1rem;
        margin: 1rem 0;
        color: #166534 !important;
        line-height: 1.5;

        overflow: visible !important;
        white-space: normal !important;
    }

    .estado-alerta {
        background: #fffbeb;
        border: 1px solid #fde68a;
        border-radius: 14px;
        padding: 1rem 1.1rem;
        margin: 1rem 0;
        color: #92400e !important;
        line-height: 1.5;

        overflow: visible !important;
        white-space: normal !important;
    }


    /* ======================================================
       ARCHIVO CARGADO
       ====================================================== */

    .archivo-ok {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 0.65rem 0.8rem;
        margin-top: -0.4rem;
        margin-bottom: 0.8rem;
        color: #334155 !important;
        font-size: 0.88rem;
        overflow-wrap: anywhere;
    }


    /* ======================================================
       CAPTIONS
       ====================================================== */

    [data-testid="stCaptionContainer"] {
        color: #64748b !important;
    }

    .stCaption {
        color: #64748b !important;
    }


    /* ======================================================
       CELULAR
       ====================================================== */

    @media (max-width: 768px) {

        .block-container {
            padding-top: 0.8rem;
            padding-left: 0.7rem;
            padding-right: 0.7rem;
            padding-bottom: 2rem;

            width: 100% !important;
            max-width: 100% !important;

            overflow: visible !important;
        }


        /* --------------------------------------------------
           TITULO PRINCIPAL
           -------------------------------------------------- */

        .titulo-principal {
            font-size: 1.55rem;
            line-height: 1.25;

            display: block !important;

            width: 100% !important;
            max-width: 100% !important;

            color: #0f172a !important;

            overflow: visible !important;
            white-space: normal !important;
            word-break: normal !important;
            overflow-wrap: break-word !important;

            margin-right: 0 !important;
            padding-right: 0 !important;
        }


        .subtitulo-principal {
            font-size: 0.88rem;
            line-height: 1.5;

            width: 100% !important;
            max-width: 100% !important;

            color: #64748b !important;

            overflow: visible !important;
            white-space: normal !important;
            word-break: normal !important;
            overflow-wrap: break-word !important;
        }


        /* --------------------------------------------------
           TITULOS DE SECCION
           -------------------------------------------------- */

        .seccion-titulo {
            font-size: 1.15rem;
            line-height: 1.35;

            width: 100% !important;
            max-width: 100% !important;

            color: #0f172a !important;

            overflow: visible !important;
            white-space: normal !important;
            word-break: normal !important;
            overflow-wrap: break-word !important;
        }


        .seccion-descripcion {
            font-size: 0.82rem;
            line-height: 1.45;

            color: #64748b !important;

            width: 100% !important;
            max-width: 100% !important;

            overflow: visible !important;
            white-space: normal !important;
            word-break: normal !important;
            overflow-wrap: break-word !important;
        }


        /* --------------------------------------------------
           SUBHEADERS STREAMLIT
           -------------------------------------------------- */

        h1,
        h2,
        h3 {
            color: #0f172a !important;

            overflow: visible !important;
            white-space: normal !important;
            word-break: normal !important;
            overflow-wrap: break-word !important;
        }


        /* --------------------------------------------------
           COLUMNAS
           -------------------------------------------------- */

        [data-testid="stHorizontalBlock"] {
            flex-wrap: wrap !important;
            gap: 0.55rem !important;

            width: 100% !important;

            overflow: visible !important;
        }


        /* --------------------------------------------------
           KPI
           -------------------------------------------------- */

        [data-testid="stMetric"] {
            min-height: 78px;
            padding: 0.65rem 0.7rem;
            margin-bottom: 0.35rem;

            background: #ffffff !important;

            overflow: visible !important;
        }


        [data-testid="stMetricLabel"] {
            font-size: 0.7rem;
            line-height: 1.25;

            color: #475569 !important;

            overflow: visible !important;
            white-space: normal !important;
            word-break: normal !important;
        }


        [data-testid="stMetricValue"] {
            font-size: 1.05rem;
            line-height: 1.2;

            color: #0f172a !important;

            overflow: visible !important;
            white-space: normal !important;
            word-break: normal !important;
        }


        /* --------------------------------------------------
           FILE UPLOADER
           -------------------------------------------------- */

        [data-testid="stFileUploaderDropzone"] {
            padding: 0.7rem;
        }


        /* --------------------------------------------------
           BOTONES
           -------------------------------------------------- */

        .stButton > button,
        .stDownloadButton > button {
            width: 100%;
            min-height: 2.9rem;
        }


        /* --------------------------------------------------
           TABS
           -------------------------------------------------- */

        [data-baseweb="tab-list"] {
            overflow-x: auto !important;
            overflow-y: hidden !important;
            white-space: nowrap !important;
            scrollbar-width: none;
            display: flex !important;
        }

        [data-baseweb="tab-list"]::-webkit-scrollbar {
            display: none;
        }

        button[data-baseweb="tab"] {
            min-width: max-content !important;
            padding-left: 0.7rem !important;
            padding-right: 0.7rem !important;
            font-size: 0.8rem !important;
        }


        /* --------------------------------------------------
           DATAFRAME
           -------------------------------------------------- */

        [data-testid="stDataFrame"] {
            font-size: 0.74rem;
            width: 100% !important;
        }


        /* --------------------------------------------------
           TEXTO
           -------------------------------------------------- */

        .stCaption {
            font-size: 0.76rem;
            color: #64748b !important;

            overflow: visible !important;
            white-space: normal !important;
        }
    }


    /* ======================================================
       CELULARES PEQUEÑOS
       ====================================================== */

    @media (max-width: 480px) {

        .block-container {
            padding-left: 0.5rem;
            padding-right: 0.5rem;

            width: 100% !important;
            max-width: 100% !important;

            overflow: visible !important;
        }


        .titulo-principal {
            font-size: 1.38rem;
            line-height: 1.25;

            color: #0f172a !important;

            overflow: visible !important;
            white-space: normal !important;
            word-break: normal !important;
            overflow-wrap: break-word !important;
        }


        .subtitulo-principal {
            font-size: 0.82rem;

            color: #64748b !important;

            overflow: visible !important;
            white-space: normal !important;
        }


        .seccion-titulo {
            font-size: 1.05rem;
            line-height: 1.35;

            color: #0f172a !important;

            overflow: visible !important;
            white-space: normal !important;
            word-break: normal !important;
            overflow-wrap: break-word !important;
        }


        .seccion-descripcion {
            color: #64748b !important;

            overflow: visible !important;
            white-space: normal !important;
        }


        [data-testid="stMetric"] {
            padding: 0.55rem;
            min-height: 72px;

            background: #ffffff !important;

            overflow: visible !important;
        }


        [data-testid="stMetricLabel"] {
            font-size: 0.64rem;

            color: #475569 !important;

            overflow: visible !important;
            white-space: normal !important;
            word-break: normal !important;
        }


        [data-testid="stMetricValue"] {
            font-size: 0.92rem;

            color: #0f172a !important;

            overflow: visible !important;
            white-space: normal !important;
            word-break: normal !important;
        }


        button[data-baseweb="tab"] {
            font-size: 0.74rem !important;
            padding-left: 0.55rem !important;
            padding-right: 0.55rem !important;
        }

    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def obtener_estado_normalizado(df):

    if df is None or not isinstance(
        df,
        pd.DataFrame,
    ):
        return pd.Series(dtype="object")

    if "Estado" not in df.columns:
        return pd.Series(
            [""] * len(df),
            index=df.index,
        )

    return (
        df["Estado"]
        .astype(str)
        .str.strip()
        .str.upper()
    )


def filtrar_columnas(
    df,
    columnas,
):

    if df is None or not isinstance(
        df,
        pd.DataFrame,
    ):
        return pd.DataFrame()

    columnas_validas = [
        columna
        for columna in columnas
        if columna in df.columns
    ]

    if not columnas_validas:
        return pd.DataFrame(index=df.index)

    return df[columnas_validas].copy()


def obtener_firma_archivo(archivo):

    if archivo is None:
        return None

    try:

        contenido = archivo.getvalue()

        return hashlib.md5(
            contenido
        ).hexdigest()

    except Exception:

        return (
            f"{archivo.name}-"
            f"{getattr(archivo, 'size', 0)}"
        )


def limpiar_resultado_actual():

    claves = [
        "resultado",
        "ultimo_archivo_historial",
        "ultima_conciliacion_fecha",
        "ultima_conciliacion_archivo",
    ]

    for clave in claves:

        st.session_state.pop(
            clave,
            None,
        )


# ============================================================
# CONTROL DE ARCHIVOS
# ============================================================

def controlar_cambio_archivos(
    archivo_facturacion,
    archivo_pagos,
):

    firma_facturacion = obtener_firma_archivo(
        archivo_facturacion
    )

    firma_pagos = obtener_firma_archivo(
        archivo_pagos
    )

    firma_actual = (
        firma_facturacion,
        firma_pagos,
    )

    firma_anterior = st.session_state.get(
        "firma_archivos_procesados"
    )

    if (
        firma_anterior is not None
        and firma_actual != firma_anterior
    ):

        limpiar_resultado_actual()

    st.session_state[
        "firma_archivos_actuales"
    ] = firma_actual


# ============================================================
# HISTORIAL
# ============================================================

def cargar_historial():

    if not HISTORIAL_JSON.exists():
        return []

    try:

        with open(
            HISTORIAL_JSON,
            "r",
            encoding="utf-8",
        ) as archivo:

            datos = json.load(archivo)

        if isinstance(datos, list):
            return datos

        return []

    except Exception:

        return []


def guardar_historial(historial):

    try:

        with open(
            HISTORIAL_JSON,
            "w",
            encoding="utf-8",
        ) as archivo:

            json.dump(
                historial,
                archivo,
                ensure_ascii=False,
                indent=4,
            )

        return True

    except OSError as error:

        st.error(
            f"No se pudo guardar historial.json: {error}"
        )

        return False


def sincronizar_resultado_con_historial():

    nombre_actual = st.session_state.get(
        "ultima_conciliacion_archivo"
    )

    if not nombre_actual:
        return

    historial = cargar_historial()

    existe_registro = any(
        Path(
            str(
                registro.get(
                    "archivo_excel",
                    "",
                )
            )
        ).name
        == Path(
            str(nombre_actual)
        ).name
        for registro in historial
    )

    archivo_existe = (
        HISTORIAL_DIR
        / Path(
            str(nombre_actual)
        ).name
    ).exists()

    if not existe_registro or not archivo_existe:

        limpiar_resultado_actual()

        st.session_state.pop(
            "firma_archivos_procesados",
            None,
        )

        st.session_state.pop(
            "firma_archivos_actuales",
            None,
        )


def registrar_conciliacion_historial(
    metricas,
    nombre_excel,
    fecha,
):

    historial = cargar_historial()

    registro = {

        "fecha": fecha,

        "archivo_excel": nombre_excel,

        "cantidad_facturas": int(
            metricas.get(
                "cantidad_facturas",
                0,
            )
            or 0
        ),

        "cantidad_pagos": int(
            metricas.get(
                "cantidad_pagos",
                0,
            )
            or 0
        ),

        "cantidad_conciliados": int(
            metricas.get(
                "cantidad_conciliados",
                0,
            )
            or 0
        ),

        "cantidad_sin_factura": int(
            metricas.get(
                "cantidad_sin_factura",
                0,
            )
            or 0
        ),

        "total_facturado": float(
            metricas.get(
                "total_facturado",
                0,
            )
            or 0
        ),

        "total_pagos_banco": float(
            metricas.get(
                "total_pagos_banco",
                0,
            )
            or 0
        ),

        "total_conciliado": float(
            metricas.get(
                "total_conciliado",
                0,
            )
            or 0
        ),

        "total_sin_factura": float(
            metricas.get(
                "total_sin_factura",
                0,
            )
            or 0
        ),

        "diferencia": float(
            metricas.get(
                "diferencia",
                0,
            )
            or 0
        ),
    }

    historial.append(
        registro
    )

    return guardar_historial(
        historial
    )


# ============================================================
# GENERAR EXCEL
# ============================================================

def generar_excel_completo(
    resultado_final,
    conciliados,
    pendientes,
    pagos_sin_factura,
    pagos_banco,
    metricas,
):

    output = BytesIO()

    resumen = pd.DataFrame(
        {
            "Indicador": [
                "Cantidad de facturas",
                "Cantidad de pagos bancarios",
                "Cantidad conciliada",
                "Cantidad sin factura",
                "Total facturado",
                "Total pagos bancarios",
                "Total conciliado",
                "Total sin factura",
                "Diferencia",
            ],

            "Valor": [
                metricas.get(
                    "cantidad_facturas",
                    0,
                ),
                metricas.get(
                    "cantidad_pagos",
                    0,
                ),
                metricas.get(
                    "cantidad_conciliados",
                    0,
                ),
                metricas.get(
                    "cantidad_sin_factura",
                    0,
                ),
                metricas.get(
                    "total_facturado",
                    0,
                ),
                metricas.get(
                    "total_pagos_banco",
                    0,
                ),
                metricas.get(
                    "total_conciliado",
                    0,
                ),
                metricas.get(
                    "total_sin_factura",
                    0,
                ),
                metricas.get(
                    "diferencia",
                    0,
                ),
            ],
        }
    )

    hojas = {

        "Resumen":
            resumen,

        "Control de pagos":
            resultado_final,

        "Conciliados":
            conciliados,

        "Pendientes":
            pendientes,

        "Sin factura":
            pagos_sin_factura,

        "Pagos bancarios":
            pagos_banco,
    }

    with pd.ExcelWriter(
        output,
        engine="openpyxl",
    ) as writer:

        for nombre, dataframe in hojas.items():

            if dataframe is None:
                dataframe = pd.DataFrame()

            dataframe.to_excel(
                writer,
                index=False,
                sheet_name=nombre,
            )

        workbook = writer.book

        for nombre, dataframe in hojas.items():

            worksheet = workbook[nombre]

            aplicar_formato_hoja(
                worksheet,
                dataframe,
                formato_moneda=(
                    nombre != "Resumen"
                ),
            )

            if nombre != "Resumen":

                aplicar_colores_estado(
                    worksheet,
                    dataframe,
                )

        worksheet = workbook["Resumen"]

        worksheet.insert_rows(
            1,
            3,
        )

        worksheet["A1"] = (
            "RESUMEN DE CONCILIACIÓN"
        )

        worksheet["A1"].font = Font(
            bold=True,
            size=16,
            color="1F4E78",
        )

        worksheet["A2"] = (
            "Resultado generado automáticamente"
        )

        worksheet["A2"].font = Font(
            italic=True,
            color="666666",
        )

        worksheet.column_dimensions[
            "A"
        ].width = 35

        worksheet.column_dimensions[
            "B"
        ].width = 22

        for fila in range(5, 14):

            indicador = str(
                worksheet.cell(
                    fila,
                    1,
                ).value
            ).lower()

            if "cantidad" in indicador:

                worksheet.cell(
                    fila,
                    2,
                ).number_format = "0"

            else:

                worksheet.cell(
                    fila,
                    2,
                ).number_format = (
                    "$ #,##0.00"
                )

        worksheet.freeze_panes = "A5"

    output.seek(0)

    return output.getvalue()


# ============================================================
# FORMATO EXCEL
# ============================================================

def aplicar_formato_hoja(
    worksheet,
    dataframe,
    formato_moneda=True,
):

    header_fill = PatternFill(
        fill_type="solid",
        fgColor="1F4E78",
    )

    header_font = Font(
        color="FFFFFF",
        bold=True,
    )

    header_alignment = Alignment(
        horizontal="center",
        vertical="center",
    )

    thin_border = Border(
        bottom=Side(
            style="thin",
            color="D9E1F2",
        )
    )

    for cell in worksheet[1]:

        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_alignment
        cell.border = thin_border

    worksheet.freeze_panes = "A2"

    if worksheet.max_row > 1:

        worksheet.auto_filter.ref = (
            f"A1:"
            f"{get_column_letter(worksheet.max_column)}"
            f"{worksheet.max_row}"
        )

    worksheet.row_dimensions[1].height = 25

    for numero_columna, nombre_columna in enumerate(
        dataframe.columns,
        start=1,
    ):

        letra = get_column_letter(
            numero_columna
        )

        max_length = len(
            str(nombre_columna)
        )

        try:

            for valor in dataframe[
                nombre_columna
            ].head(500):

                if pd.notna(valor):

                    max_length = max(
                        max_length,
                        len(str(valor)),
                    )

        except Exception:

            pass

        worksheet.column_dimensions[
            letra
        ].width = min(
            max(max_length + 2, 12),
            35,
        )

    for numero_columna, nombre_columna in enumerate(
        dataframe.columns,
        start=1,
    ):

        nombre_lower = str(
            nombre_columna
        ).lower()

        if "fecha" in nombre_lower:

            for fila in range(
                2,
                worksheet.max_row + 1,
            ):

                worksheet.cell(
                    fila,
                    numero_columna,
                ).number_format = (
                    "dd/mm/yyyy"
                )

        if (
            formato_moneda
            and (
                nombre_lower == "total"
                or nombre_lower == "importe"
                or "importe" in nombre_lower
            )
        ):

            for fila in range(
                2,
                worksheet.max_row + 1,
            ):

                worksheet.cell(
                    fila,
                    numero_columna,
                ).number_format = (
                    "$ #,##0.00"
                )

    for fila in worksheet.iter_rows():

        for cell in fila:

            cell.alignment = Alignment(
                vertical="center"
            )


# ============================================================
# COLORES POR ESTADO
# ============================================================

def aplicar_colores_estado(
    worksheet,
    dataframe,
):

    if dataframe is None or dataframe.empty:
        return

    if "Estado" not in dataframe.columns:
        return

    indice_estado = (
        dataframe.columns.get_loc(
            "Estado"
        )
        + 1
    )

    columna_estado = get_column_letter(
        indice_estado
    )

    fila_inicio = 2
    fila_fin = len(dataframe) + 1

    columna_fin = get_column_letter(
        len(dataframe.columns)
    )

    rango = (
        f"A{fila_inicio}:"
        f"{columna_fin}{fila_fin}"
    )

    verde = PatternFill(
        fill_type="solid",
        fgColor="C6EFCE",
    )

    amarillo = PatternFill(
        fill_type="solid",
        fgColor="FFEB9C",
    )

    rojo = PatternFill(
        fill_type="solid",
        fgColor="FFC7CE",
    )

    azul = PatternFill(
        fill_type="solid",
        fgColor="DDEBF7",
    )

    reglas = [

        FormulaRule(
            formula=[
                f'${columna_estado}2="PAGADO BANCO"'
            ],
            fill=verde,
        ),

        FormulaRule(
            formula=[
                f'${columna_estado}2="PENDIENTE REVISION"'
            ],
            fill=amarillo,
        ),

        FormulaRule(
            formula=[
                f'${columna_estado}2="IMPAGA"'
            ],
            fill=rojo,
        ),

        FormulaRule(
            formula=[
                f'${columna_estado}2="PAGADO MANUAL"'
            ],
            fill=azul,
        ),
    ]

    for regla in reglas:

        worksheet.conditional_formatting.add(
            rango,
            regla,
        )


# ============================================================
# GUARDAR EXCEL EN HISTORIAL
# ============================================================

def guardar_excel_historial(
    contenido_excel,
):

    HISTORIAL_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    nombre_archivo = (
        f"conciliacion_{timestamp}.xlsx"
    )

    ruta_archivo = (
        HISTORIAL_DIR
        / nombre_archivo
    )

    with open(
        ruta_archivo,
        "wb",
    ) as archivo:

        archivo.write(
            contenido_excel
        )

    return ruta_archivo


# ============================================================
# CABECERA
# ============================================================

st.markdown(
    "<div class='titulo-principal'>"
    "📊 Conciliación de pagos"
    "</div>",
    unsafe_allow_html=True,
)

st.markdown(
    "<div class='subtitulo-principal'>"
    "Cargá la facturación y los pagos bancarios "
    "para ejecutar el proceso automático de conciliación."
    "</div>",
    unsafe_allow_html=True,
)


# ============================================================
# ARCHIVOS DE ENTRADA
# ============================================================

st.markdown(
    "<div class='seccion-titulo'>"
    "📂 Archivos de entrada"
    "</div>",
    unsafe_allow_html=True,
)

st.markdown(
    "<div class='seccion-descripcion'>"
    "Seleccioná los archivos que querés utilizar "
    "en esta conciliación."
    "</div>",
    unsafe_allow_html=True,
)


col1, col2 = st.columns(
    2,
    gap="medium",
)


with col1:

    archivo_facturacion = st.file_uploader(
        "📄 Facturación",
        type=["xlsx"],
        key="facturacion",
        help="Archivo Excel con la facturación.",
    )

    if archivo_facturacion:

        st.markdown(
            f"""
            <div class="archivo-ok">
                ✅ <strong>Archivo cargado</strong><br>
                {archivo_facturacion.name}
            </div>
            """,
            unsafe_allow_html=True,
        )


with col2:

    archivo_pagos = st.file_uploader(
        "🏦 Pagos bancarios",
        type=["xls", "xlsx"],
        key="pagos",
        help="Archivo Excel con los movimientos bancarios.",
    )

    if archivo_pagos:

        st.markdown(
            f"""
            <div class="archivo-ok">
                ✅ <strong>Archivo cargado</strong><br>
                {archivo_pagos.name}
            </div>
            """,
            unsafe_allow_html=True,
        )


# ============================================================
# DETECTAR CAMBIOS
# ============================================================

controlar_cambio_archivos(
    archivo_facturacion,
    archivo_pagos,
)


# ============================================================
# VISTA PREVIA
# ============================================================

if archivo_facturacion or archivo_pagos:

    st.divider()

    st.markdown(
        "<div class='seccion-titulo'>"
        "👁️ Vista previa"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "<div class='seccion-descripcion'>"
        "Revisá rápidamente los primeros registros "
        "antes de ejecutar la conciliación."
        "</div>",
        unsafe_allow_html=True,
    )


    if archivo_facturacion:

        st.subheader(
            "📄 Facturación"
        )

        try:

            archivo_facturacion.seek(0)

            facturas_preview = pd.read_excel(
                archivo_facturacion,
                header=1,
            )

            st.dataframe(
                facturas_preview.head(10),
                width="stretch",
                hide_index=True,
            )

            st.caption(
                f"📄 {len(facturas_preview):,} "
                "registro(s) encontrados."
            )

        except Exception as error:

            st.error(
                f"No se pudo leer facturación: {error}"
            )


    if archivo_pagos:

        st.subheader(
            "🏦 Pagos bancarios"
        )

        try:

            archivo_pagos.seek(0)

            pagos_preview = pd.read_excel(
                archivo_pagos,
                header=2,
            )

            st.dataframe(
                pagos_preview.head(10),
                width="stretch",
                hide_index=True,
            )

            st.caption(
                f"🏦 {len(pagos_preview):,} "
                "registro(s) encontrados."
            )

        except Exception as error:

            st.error(
                f"No se pudo leer pagos: {error}"
            )


# ============================================================
# EJECUTAR ETL
# ============================================================

if archivo_facturacion and archivo_pagos:

    st.divider()

    st.markdown(
        "<div class='seccion-titulo'>"
        "🚀 Ejecutar conciliación"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "<div class='seccion-descripcion'>"
        "Los dos archivos están listos. "
        "Ejecutá el proceso para comparar facturación "
        "contra pagos bancarios."
        "</div>",
        unsafe_allow_html=True,
    )

    ejecutar = st.button(
        "🚀 Ejecutar conciliación",
        type="primary",
        width="stretch",
    )

    if ejecutar:

        try:

            with st.spinner(
                "Procesando archivos y conciliando pagos..."
            ):

                archivo_facturacion.seek(0)
                archivo_pagos.seek(0)

                resultado_etl = ejecutar_etl(
                    archivo_facturacion,
                    archivo_pagos,
                )


            # =================================================
            # VALIDACIONES
            # =================================================

            if resultado_etl is None:

                st.error(
                    "❌ El pipeline devolvió None."
                )

                st.stop()


            if not isinstance(
                resultado_etl,
                dict,
            ):

                st.error(
                    "❌ El pipeline devolvió un tipo incorrecto."
                )

                st.write(
                    "Tipo recibido:",
                    type(resultado_etl),
                )

                st.stop()


            claves_requeridas = [
                "facturas",
                "pagos",
                "resultado",
                "pagos_banco",
                "metricas",
                "detalle_clientes",
            ]


            faltantes = [
                clave
                for clave in claves_requeridas
                if clave not in resultado_etl
            ]


            if faltantes:

                st.error(
                    "❌ El resultado del ETL está incompleto."
                )

                st.write(
                    "Faltantes:",
                    faltantes,
                )

                st.stop()


            resultado_final = resultado_etl[
                "resultado"
            ]

            metricas = resultado_etl[
                "metricas"
            ]


            if not isinstance(
                resultado_final,
                pd.DataFrame,
            ):

                st.error(
                    "❌ 'resultado' no es un DataFrame."
                )

                st.stop()


            if not isinstance(
                metricas,
                dict,
            ):

                st.error(
                    "❌ 'metricas' no es un diccionario."
                )

                st.stop()


            # =================================================
            # GUARDAR RESULTADO
            # =================================================

            st.session_state[
                "resultado"
            ] = resultado_etl

            st.session_state[
                "firma_archivos_procesados"
            ] = st.session_state.get(
                "firma_archivos_actuales"
            )


            # =================================================
            # FECHA
            # =================================================

            fecha_ejecucion = (
                datetime.now().strftime(
                    "%d/%m/%Y %H:%M:%S"
                )
            )

            st.session_state[
                "ultima_conciliacion_fecha"
            ] = fecha_ejecucion


            # =================================================
            # ESTADOS
            # =================================================

            estados = obtener_estado_normalizado(
                resultado_final
            )


            conciliados = resultado_final[
                estados == "PAGADO BANCO"
            ].copy()


            pendientes = resultado_final[
                estados == "PENDIENTE REVISION"
            ].copy()


            pagos_sin_factura = resultado_final[
                estados == "PAGO BANCO SIN FACTURA"
            ].copy()


            # =================================================
            # GENERAR EXCEL
            # =================================================

            archivo_excel = generar_excel_completo(
                resultado_final=resultado_final,
                conciliados=conciliados,
                pendientes=pendientes,
                pagos_sin_factura=pagos_sin_factura,
                pagos_banco=resultado_etl[
                    "pagos_banco"
                ],
                metricas=metricas,
            )


            # =================================================
            # GUARDAR HISTORIAL
            # =================================================

            ruta_guardada = guardar_excel_historial(
                archivo_excel
            )


            st.session_state[
                "ultimo_archivo_historial"
            ] = str(
                ruta_guardada
            )


            st.session_state[
                "ultima_conciliacion_archivo"
            ] = ruta_guardada.name


            historial_guardado = (
                registrar_conciliacion_historial(
                    metricas=metricas,
                    nombre_excel=ruta_guardada.name,
                    fecha=fecha_ejecucion,
                )
            )


            # =================================================
            # ÉXITO
            # =================================================

            st.success(
                "✅ Conciliación ejecutada correctamente."
            )

            st.success(
                f"💾 Resultado guardado: "
                f"{ruta_guardada.name}"
            )


            if historial_guardado:

                st.success(
                    "📚 La ejecución también fue agregada "
                    "al historial."
                )

            else:

                st.warning(
                    "⚠️ La conciliación fue procesada "
                    "y el Excel fue guardado, pero no "
                    "se pudo actualizar historial.json."
                )


            # =================================================
            # RESUMEN DEL PROCESAMIENTO
            # =================================================

            st.divider()

            st.markdown(
                "<div class='seccion-titulo'>"
                "📊 Resultado de la conciliación"
                "</div>",
                unsafe_allow_html=True,
            )

            st.markdown(
                "<div class='seccion-descripcion'>"
                "Resumen de los registros procesados "
                "en esta ejecución."
                "</div>",
                unsafe_allow_html=True,
            )


            # =================================================
            # RESUMEN DE REGISTROS
            # =================================================

            st.subheader(
                "📦 Resumen de registros"
            )


            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "📄 Facturas",
                    f"{metricas.get('cantidad_facturas', 0):,}",
                )

            with col2:

                st.metric(
                    "🏦 Pagos",
                    f"{metricas.get('cantidad_pagos', 0):,}",
                )


            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "✅ Conciliados",
                    f"{metricas.get('cantidad_conciliados', 0):,}",
                )

            with col2:

                st.metric(
                    "⚠️ Sin factura",
                    f"{metricas.get('cantidad_sin_factura', 0):,}",
                )


            # =================================================
            # IMPORTES
            # =================================================

            st.subheader(
                "💰 Resumen financiero"
            )


            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "Total facturado",
                    f"${metricas.get('total_facturado', 0):,.2f}",
                )

            with col2:

                st.metric(
                    "Pagos banco",
                    f"${metricas.get('total_pagos_banco', 0):,.2f}",
                )


            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "Conciliado",
                    f"${metricas.get('total_conciliado', 0):,.2f}",
                )

            with col2:

                st.metric(
                    "Sin factura",
                    f"${metricas.get('total_sin_factura', 0):,.2f}",
                )


            # =================================================
            # DIFERENCIA
            # =================================================

            diferencia = float(
                metricas.get(
                    "diferencia",
                    0,
                )
            )


            st.subheader(
                "🔎 Estado de conciliación"
            )


            if abs(diferencia) < 0.01:

                st.markdown(
                    f"""
                    <div class="estado-ok">
                        <strong>🟢 Conciliación correcta</strong><br>
                        El proceso no presenta diferencias significativas.
                        Diferencia:
                        <strong>${diferencia:,.2f}</strong>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            else:

                st.markdown(
                    f"""
                    <div class="estado-alerta">
                        <strong>🟠 Existen diferencias</strong><br>
                        Revisá las operaciones pendientes.
                        Diferencia:
                        <strong>${diferencia:,.2f}</strong>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


        except Exception as error:

            st.error(
                "❌ Ocurrió un error durante "
                "el procesamiento."
            )

            st.exception(error)


else:

    st.info(
        "ℹ️ Cargá los dos archivos para "
        "habilitar la conciliación."
    )


# ============================================================
# RECUPERAR RESULTADO ACTUAL
# ============================================================

sincronizar_resultado_con_historial()


resultado_guardado = st.session_state.get(
    "resultado",
    None,
)


if resultado_guardado is None:

    st.stop()


# ============================================================
# EXTRAER DATOS
# ============================================================

facturas = resultado_guardado[
    "facturas"
]

pagos = resultado_guardado[
    "pagos"
]

resultado_final = resultado_guardado[
    "resultado"
]

pagos_banco = resultado_guardado[
    "pagos_banco"
]

metricas = resultado_guardado[
    "metricas"
]

detalle_clientes = resultado_guardado[
    "detalle_clientes"
]


# ============================================================
# ESTADOS
# ============================================================

estados = obtener_estado_normalizado(
    resultado_final
)


conciliados = resultado_final[
    estados == "PAGADO BANCO"
].copy()


pendientes = resultado_final[
    estados == "PENDIENTE REVISION"
].copy()


pagos_sin_factura = resultado_final[
    estados == "PAGO BANCO SIN FACTURA"
].copy()


# ============================================================
# INFORMACIÓN DE ACTUALIZACIÓN
# ============================================================

st.divider()

st.caption(
    "🔄 Todas las vistas corresponden "
    "a la última conciliación ejecutada."
)


if st.session_state.get(
    "ultima_conciliacion_fecha"
):

    st.caption(
        "🕐 Última actualización: "
        f"{st.session_state['ultima_conciliacion_fecha']}"
    )


# ============================================================
# DASHBOARD
# ============================================================

st.markdown(
    "<div class='seccion-titulo'>"
    "📊 Resultado del procesamiento"
    "</div>",
    unsafe_allow_html=True,
)

st.markdown(
    "<div class='seccion-descripcion'>"
    "Consultá los resultados de la última conciliación "
    "y revisá cada grupo de operaciones."
    "</div>",
    unsafe_allow_html=True,
)


# ============================================================
# RESUMEN DE REGISTROS
# ============================================================

st.subheader(
    "📦 Resumen de registros"
)


col1, col2 = st.columns(2)

with col1:

    st.metric(
        "📄 Facturas",
        f"{metricas.get('cantidad_facturas', 0):,}",
    )

with col2:

    st.metric(
        "🏦 Pagos banco",
        f"{metricas.get('cantidad_pagos', 0):,}",
    )


col1, col2 = st.columns(2)

with col1:

    st.metric(
        "✅ Conciliados",
        f"{metricas.get('cantidad_conciliados', 0):,}",
    )

with col2:

    st.metric(
        "⚠️ Sin factura",
        f"{metricas.get('cantidad_sin_factura', 0):,}",
    )


# ============================================================
# RESUMEN FINANCIERO
# ============================================================

st.subheader(
    "💰 Resumen financiero"
)


col1, col2 = st.columns(2)

with col1:

    st.metric(
        "Total facturado",
        f"${metricas.get('total_facturado', 0):,.2f}",
    )

with col2:

    st.metric(
        "Pagos banco",
        f"${metricas.get('total_pagos_banco', 0):,.2f}",
    )


col1, col2 = st.columns(2)

with col1:

    st.metric(
        "Importe conciliado",
        f"${metricas.get('total_conciliado', 0):,.2f}",
    )

with col2:

    st.metric(
        "Sin factura",
        f"${metricas.get('total_sin_factura', 0):,.2f}",
    )


# ============================================================
# ESTADO
# ============================================================

diferencia = float(
    metricas.get(
        "diferencia",
        0,
    )
)


st.subheader(
    "🔎 Estado de conciliación"
)


if abs(diferencia) < 0.01:

    st.markdown(
        f"""
        <div class="estado-ok">
            <strong>🟢 Conciliación correcta</strong><br>
            El proceso no presenta diferencias significativas.
            Diferencia:
            <strong>${diferencia:,.2f}</strong>
        </div>
        """,
        unsafe_allow_html=True,
    )

else:

    st.markdown(
        f"""
        <div class="estado-alerta">
            <strong>🟠 Existen diferencias</strong><br>
            Revisá las operaciones pendientes.
            Diferencia:
            <strong>${diferencia:,.2f}</strong>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# TABS
# ============================================================

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "📊 Resumen",
        "✅ Conciliados",
        "⚠️ Pendientes",
        "🏦 Sin factura",
        "📋 Todos",
    ]
)


# ============================================================
# TAB RESUMEN
# ============================================================

with tab1:

    st.subheader(
        "📊 Estados"
    )


    conteo = (
        estados
        .value_counts()
        .rename_axis("Estado")
        .reset_index(
            name="Cantidad"
        )
    )


    st.dataframe(
        conteo,
        width="stretch",
        hide_index=True,
    )


    st.subheader(
        "🏦 Pagos bancarios actuales"
    )


    st.dataframe(
        pagos_banco,
        width="stretch",
        hide_index=True,
    )


# ============================================================
# TAB CONCILIADOS
# ============================================================

with tab2:

    st.subheader(
        f"✅ Facturas conciliadas ({len(conciliados):,})"
    )


    columnas = [
        "Nro. deComprobante",
        "Razon Social",
        "CUIT",
        "Total",
        "Fecha Pago",
        "Nro. Transacción",
        "Estado",
    ]


    mostrar = filtrar_columnas(
        conciliados,
        columnas,
    )


    if conciliados.empty:

        st.info(
            "No hay facturas conciliadas."
        )

    else:

        st.dataframe(
            mostrar,
            width="stretch",
            hide_index=True,
        )


# ============================================================
# TAB PENDIENTES
# ============================================================

with tab3:

    st.subheader(
        f"⚠️ Pendientes ({len(pendientes):,})"
    )


    columnas = [
        "Nro. deComprobante",
        "Razon Social",
        "CUIT",
        "Total",
        "Estado",
    ]


    mostrar = filtrar_columnas(
        pendientes,
        columnas,
    )


    if pendientes.empty:

        st.success(
            "No hay facturas pendientes."
        )

    else:

        st.dataframe(
            mostrar,
            width="stretch",
            hide_index=True,
        )


# ============================================================
# TAB SIN FACTURA
# ============================================================

with tab4:

    st.subheader(
        f"🏦 Pagos sin factura ({len(pagos_sin_factura):,})"
    )


    columnas = [
        "Fecha Pago",
        "CUIT",
        "Razon Social",
        "Total",
        "Nro. Transacción",
        "Estado",
    ]


    mostrar = filtrar_columnas(
        pagos_sin_factura,
        columnas,
    )


    if pagos_sin_factura.empty:

        st.success(
            "No hay pagos sin factura."
        )

    else:

        st.dataframe(
            mostrar,
            width="stretch",
            hide_index=True,
        )


# ============================================================
# TAB TODOS
# ============================================================

with tab5:

    st.subheader(
        f"📋 Resultado completo ({len(resultado_final):,})"
    )


    st.dataframe(
        resultado_final,
        width="stretch",
        hide_index=True,
    )


# ============================================================
# DESCARGA EXCEL
# ============================================================

st.divider()

st.markdown(
    "<div class='seccion-titulo'>"
    "📥 Descargar resultados"
    "</div>",
    unsafe_allow_html=True,
)

st.markdown(
    "<div class='seccion-descripcion'>"
    "Descargá el resultado completo de la conciliación "
    "en formato Excel."
    "</div>",
    unsafe_allow_html=True,
)


archivo_excel_descarga = generar_excel_completo(
    resultado_final=resultado_final,
    conciliados=conciliados,
    pendientes=pendientes,
    pagos_sin_factura=pagos_sin_factura,
    pagos_banco=pagos_banco,
    metricas=metricas,
)


st.download_button(
    label="📊 Descargar Excel completo",
    data=archivo_excel_descarga,
    file_name="conciliacion_pagos.xlsx",
    mime=(
        "application/vnd.openxmlformats-officedocument."
        "spreadsheetml.sheet"
    ),
    type="primary",
    width="stretch",
)


# ============================================================
# HISTORIAL
# ============================================================

st.divider()

if st.button(
    "📚 Ver Historial",
    type="primary",
    width="stretch",
):

    st.switch_page(
        "pages/Historial.py"
    )