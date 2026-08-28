# ============================================================
# pages/Conciliacion.py
# ============================================================

from io import BytesIO
import html

import streamlit as st
import pandas as pd

from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from auth import proteger

# ============================================================
# CONFIGURACIÓN
# ============================================================

st.set_page_config(
    page_title="Conciliación",
    page_icon="🔎",
    layout="wide",
)

# ============================================================
# SEGURIDAD
# ============================================================

proteger()

# ============================================================
# ESTILOS GENERALES
# ============================================================

st.markdown(
    """
    <style>

    .block-container {
        max-width: 1450px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }

    /* -------------------------------------------------------
       TÍTULOS
       ------------------------------------------------------- */

    .section-title {
        font-size: 1.35rem;
        font-weight: 750;
        color: #111827;
        margin-top: 1.7rem;
        margin-bottom: 0.15rem;
    }

    .section-description {
        color: #64748b;
        font-size: 0.88rem;
        margin-bottom: 1rem;
    }

    /* -------------------------------------------------------
       HERO
       ------------------------------------------------------- */

    .hero {
        background: linear-gradient(
            135deg,
            #f8fafc 0%,
            #eef4ff 100%
        );

        border: 1px solid #e2e8f0;
        border-radius: 22px;

        padding: 1.8rem 2rem;
        margin-bottom: 1.5rem;

        box-shadow:
            0 8px 25px rgba(15, 23, 42, 0.05);
    }

    .hero-kicker {
        font-size: 0.72rem;
        font-weight: 800;
        letter-spacing: 0.12em;
        color: #64748b;
        margin-bottom: 0.35rem;
    }

    .hero-title {
        font-size: 2.25rem;
        font-weight: 800;
        color: #0f172a;
        line-height: 1.15;
        margin-bottom: 0.45rem;
    }

    .hero-description {
        color: #64748b;
        font-size: 0.98rem;
        line-height: 1.55;
        max-width: 800px;
    }

    /* -------------------------------------------------------
       ESTADO GENERAL
       ------------------------------------------------------- */

    .status-card {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1.5rem;

        padding: 1.25rem 1.4rem;
        margin-bottom: 1rem;

        border-radius: 18px;
        border: 1px solid #bbf7d0;

        background: linear-gradient(
            135deg,
            #f0fdf4,
            #ffffff
        );

        box-shadow:
            0 5px 18px rgba(15, 23, 42, 0.04);
    }

    .status-main {
        color: #166534;
        font-size: 1.05rem;
        font-weight: 800;
        margin-bottom: 0.2rem;
    }

    .status-detail {
        color: #64748b;
        font-size: 0.85rem;
    }

    .status-amount {
        color: #166534;
        font-size: 1.5rem;
        font-weight: 800;
        white-space: nowrap;
    }

    .status-warning {
        border-color: #fde68a;
        background: linear-gradient(
            135deg,
            #fffbeb,
            #ffffff
        );
    }

    .status-warning .status-main,
    .status-warning .status-amount {
        color: #92400e;
    }

    /* -------------------------------------------------------
       KPI
       ------------------------------------------------------- */

    .kpi-card {
        height: 100%;

        background: #ffffff;

        border: 1px solid #e5e7eb;
        border-radius: 18px;

        padding: 1.05rem 1.1rem;

        box-shadow:
            0 5px 18px rgba(15, 23, 42, 0.045);

        transition:
            transform 0.15s ease,
            box-shadow 0.15s ease;
    }

    .kpi-icon {
        font-size: 1.35rem;
        margin-bottom: 0.45rem;
    }

    .kpi-label {
        color: #64748b;
        font-size: 0.72rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.035em;
        margin-bottom: 0.25rem;
    }

    .kpi-value {
        color: #0f172a;
        font-size: 1.45rem;
        font-weight: 800;
        line-height: 1.25;
        overflow-wrap: anywhere;
    }

    .kpi-money {
        font-size: 1.15rem;
    }

    /* -------------------------------------------------------
       PROGRESO
       ------------------------------------------------------- */

    .progress-card {
        background: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 18px;
        padding: 1.1rem 1.2rem;
        box-shadow:
            0 5px 18px rgba(15, 23, 42, 0.04);
    }

    .progress-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 1rem;
        margin-bottom: 0.65rem;
    }

    .progress-title {
        font-size: 0.85rem;
        font-weight: 750;
        color: #334155;
    }

    .progress-value {
        font-size: 1.05rem;
        font-weight: 800;
        color: #0f172a;
    }

    .progress-track {
        height: 10px;
        width: 100%;
        background: #e2e8f0;
        border-radius: 999px;
        overflow: hidden;
    }

    .progress-fill {
        height: 100%;
        border-radius: 999px;
        background: #2563eb;
    }

    .progress-description {
        color: #64748b;
        font-size: 0.78rem;
        margin-top: 0.55rem;
    }

    /* -------------------------------------------------------
       DISTRIBUCIÓN
       ------------------------------------------------------- */

    .distribution-card {
        background: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 16px;
        padding: 1rem 1.1rem;
        margin-bottom: 0.7rem;
        box-shadow:
            0 4px 14px rgba(15, 23, 42, 0.035);
    }

    .distribution-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        margin-bottom: 0.55rem;
    }

    .distribution-name {
        color: #334155;
        font-size: 0.82rem;
        font-weight: 800;
        letter-spacing: 0.02em;
    }

    .distribution-number {
        color: #0f172a;
        font-size: 1rem;
        font-weight: 800;
    }

    .distribution-bar {
        width: 100%;
        height: 8px;
        background: #e2e8f0;
        border-radius: 999px;
        overflow: hidden;
    }

    .distribution-fill {
        height: 100%;
        background: #2563eb;
        border-radius: 999px;
    }

    .distribution-percent {
        color: #64748b;
        font-size: 0.72rem;
        margin-top: 0.4rem;
    }

    /* -------------------------------------------------------
       REGISTROS
       ------------------------------------------------------- */

    .registro-card {
        background: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 17px;
        padding: 1rem;
        margin-bottom: 0.75rem;

        box-shadow:
            0 4px 14px rgba(15, 23, 42, 0.035);
    }

    .registro-title {
        font-size: 1rem;
        font-weight: 800;
        color: #0f172a;
        margin-bottom: 0.7rem;
    }

    .dato-responsive {
        padding: 0.52rem 0;
        border-bottom: 1px solid #f1f5f9;
    }

    .dato-responsive:last-child {
        border-bottom: 0;
    }

    .dato-label {
        color: #64748b;
        font-size: 0.68rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.035em;
        margin-bottom: 0.12rem;
    }

    .dato-value {
        color: #0f172a;
        font-size: 0.91rem;
        font-weight: 600;
        line-height: 1.4;
        overflow-wrap: anywhere;
        word-break: break-word;
    }

    /* -------------------------------------------------------
       FILTROS
       ------------------------------------------------------- */

    .filter-box {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 18px;
        padding: 1rem;
        margin-bottom: 1rem;
    }

    /* -------------------------------------------------------
       RESPONSIVE
       ------------------------------------------------------- */

    @media (max-width: 768px) {

        .block-container {
            padding-left: 0.75rem;
            padding-right: 0.75rem;
            padding-top: 0.75rem;
        }

        .hero {
            padding: 1.25rem;
            border-radius: 18px;
        }

        .hero-title {
            font-size: 1.65rem;
        }

        .hero-description {
            font-size: 0.86rem;
        }

        .status-card {
            display: block;
            padding: 1rem;
        }

        .status-amount {
            margin-top: 0.7rem;
            font-size: 1.3rem;
        }

        .section-title {
            font-size: 1.15rem;
        }

        .kpi-card {
            margin-bottom: 0.65rem;
        }

        .kpi-value {
            font-size: 1.3rem;
        }

        .kpi-money {
            font-size: 1.05rem;
        }

        .progress-header {
            align-items: flex-start;
        }

        .distribution-card {
            padding: 0.9rem;
        }

        .registro-card {
            padding: 0.85rem;
        }

        .stButton > button,
        .stDownloadButton > button {
            width: 100%;
            min-height: 2.8rem;
        }

        [data-baseweb="tab-list"] {
            overflow-x: auto;
            flex-wrap: nowrap;
        }

        [data-baseweb="tab"] {
            white-space: nowrap;
            font-size: 0.82rem;
        }
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# FUNCIONES
# ============================================================

def obtener_estado_normalizado(df):

    if df is None or not isinstance(df, pd.DataFrame):
        return pd.Series(dtype="object")

    if "Estado" not in df.columns:
        return pd.Series([""] * len(df), index=df.index)

    return (
        df["Estado"]
        .astype(str)
        .str.strip()
        .str.upper()
    )


def convertir_importe_serie(df):

    if df is None or df.empty:
        return pd.Series(
            [0.0] * len(df),
            index=df.index,
        )

    candidatos = []

    for columna in df.columns:

        nombre = str(columna).strip().lower()

        if nombre == "total":
            candidatos.insert(0, columna)

        elif nombre == "importe":
            candidatos.append(columna)

        elif "importe" in nombre:
            candidatos.append(columna)

    for columna in candidatos:

        try:
            return pd.to_numeric(
                df[columna],
                errors="coerce",
            ).fillna(0)

        except Exception:
            continue

    return pd.Series(
        [0.0] * len(df),
        index=df.index,
    )


def filtrar_dataframe(
    dataframe,
    texto="",
    estado="Todos",
    importe_minimo=None,
    importe_maximo=None,
):

    if dataframe is None or not isinstance(
        dataframe,
        pd.DataFrame,
    ):
        return pd.DataFrame()

    resultado = dataframe.copy()

    if (
        estado != "Todos"
        and "Estado" in resultado.columns
    ):

        estados = obtener_estado_normalizado(resultado)

        resultado = resultado[
            estados == estado.upper()
        ].copy()

    texto = str(texto).strip().lower()

    if texto:

        mascara = pd.Series(
            False,
            index=resultado.index,
        )

        for columna in resultado.columns:

            try:

                mascara = (
                    mascara
                    |
                    resultado[columna]
                    .astype(str)
                    .str.lower()
                    .str.contains(
                        texto,
                        na=False,
                        regex=False,
                    )
                )

            except Exception:
                pass

        resultado = resultado[mascara].copy()

    importes = convertir_importe_serie(resultado)

    if importe_minimo is not None:

        resultado = resultado[
            importes >= importe_minimo
        ].copy()

        importes = convertir_importe_serie(resultado)

    if importe_maximo is not None:

        resultado = resultado[
            importes <= importe_maximo
        ].copy()

    return resultado


def generar_excel(dataframe):

    output = BytesIO()

    if dataframe is None:
        dataframe = pd.DataFrame()

    with pd.ExcelWriter(
        output,
        engine="openpyxl",
    ) as writer:

        dataframe.to_excel(
            writer,
            index=False,
            sheet_name="Conciliación",
        )

        worksheet = writer.book["Conciliación"]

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

        border = Border(
            bottom=Side(
                style="thin",
                color="D9E1F2",
            )
        )

        for cell in worksheet[1]:

            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = header_alignment
            cell.border = border

        worksheet.freeze_panes = "A2"

        if worksheet.max_row > 1:

            worksheet.auto_filter.ref = (
                f"A1:"
                f"{get_column_letter(worksheet.max_column)}"
                f"{worksheet.max_row}"
            )

        for numero_columna, nombre_columna in enumerate(
            dataframe.columns,
            start=1,
        ):

            letra = get_column_letter(numero_columna)

            max_length = len(str(nombre_columna))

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

            worksheet.column_dimensions[letra].width = min(
                max(max_length + 2, 12),
                35,
            )

        for numero_columna, nombre_columna in enumerate(
            dataframe.columns,
            start=1,
        ):

            nombre = str(
                nombre_columna
            ).lower().strip()

            if "fecha" in nombre:

                for fila in range(
                    2,
                    worksheet.max_row + 1,
                ):

                    worksheet.cell(
                        fila,
                        numero_columna,
                    ).number_format = "dd/mm/yyyy"

            if (
                nombre == "total"
                or nombre == "importe"
                or "importe" in nombre
            ):

                for fila in range(
                    2,
                    worksheet.max_row + 1,
                ):

                    worksheet.cell(
                        fila,
                        numero_columna,
                    ).number_format = "$ #,##0.00"

    output.seek(0)

    return output.getvalue()


# ============================================================
# TARJETA HTML SEGURA
# ============================================================

def mostrar_tarjeta_kpi(
    icono,
    etiqueta,
    valor,
    clase="",
):

    st.html(
        f"""
        <div class="kpi-card">

            <div class="kpi-icon">
                {html.escape(str(icono))}
            </div>

            <div class="kpi-label">
                {html.escape(str(etiqueta))}
            </div>

            <div class="kpi-value {html.escape(str(clase))}">
                {html.escape(str(valor))}
            </div>

        </div>
        """
    )


# ============================================================
# REGISTROS RESPONSIVE
# ============================================================

def mostrar_dataframe_responsive(
    dataframe,
    titulo_fila="Registro",
    max_filas=None,
):

    if dataframe is None or not isinstance(
        dataframe,
        pd.DataFrame,
    ):
        return

    datos = dataframe.copy()

    if max_filas is not None:
        datos = datos.head(max_filas)

    if datos.empty:

        st.info(
            "No hay registros para mostrar."
        )

        return

    st.caption(
        f"Mostrando {len(datos):,} registro(s)."
    )

    for numero, (_, fila) in enumerate(
        datos.iterrows(),
        start=1,
    ):

        contenido = f"""
        <div class="registro-card">

            <div class="registro-title">
                {html.escape(str(titulo_fila))} #{numero}
            </div>
        """

        for columna in datos.columns:

            valor = fila[columna]

            if pd.isna(valor):

                texto = "—"

            elif isinstance(valor, float):

                texto = f"{valor:,.2f}"

            else:

                texto = str(valor)

            contenido += f"""
                <div class="dato-responsive">

                    <div class="dato-label">
                        {html.escape(str(columna))}
                    </div>

                    <div class="dato-value">
                        {html.escape(texto)}
                    </div>

                </div>
            """

        contenido += "</div>"

        st.html(contenido)


# ============================================================
# RESULTADO
# ============================================================

resultado_guardado = st.session_state.get(
    "resultado",
    None,
)


# ============================================================
# HERO
# ============================================================

st.html(
    """
    <div class="hero">

        <div class="hero-kicker">
            CONTROL FINANCIERO
        </div>

        <div class="hero-title">
            🔎 Centro de conciliación
        </div>

        <div class="hero-description">
            Analizá, filtrá y revisá en detalle
            los pagos bancarios y su correspondencia
            con la facturación.
        </div>

    </div>
    """
)


# ============================================================
# VALIDAR RESULTADO
# ============================================================

if resultado_guardado is None:

    st.info(
        "ℹ️ Todavía no existe una conciliación procesada."
    )

    st.markdown(
        """
        Para comenzar:

        1. Ingresá en **Procesar**.
        2. Cargá facturación y pagos bancarios.
        3. Ejecutá la conciliación.
        4. Volvé a esta sección.
        """
    )

    if st.button(
        "📁 Ir a Procesar",
        type="primary",
        width="stretch",
    ):

        st.switch_page(
            "pages/Procesar.py"
        )

    st.stop()


if not isinstance(
    resultado_guardado,
    dict,
):

    st.error(
        "❌ El resultado almacenado no tiene un formato válido."
    )

    st.stop()


claves_requeridas = [
    "facturas",
    "pagos",
    "resultado",
    "pagos_banco",
    "metricas",
]

faltantes = [
    clave
    for clave in claves_requeridas
    if clave not in resultado_guardado
]

if faltantes:

    st.error(
        "❌ Faltan datos necesarios para mostrar la conciliación."
    )

    st.write(
        "Claves faltantes:",
        faltantes,
    )

    st.stop()


# ============================================================
# DATOS
# ============================================================

facturas = resultado_guardado["facturas"]
pagos = resultado_guardado["pagos"]
resultado_final = resultado_guardado["resultado"]
pagos_banco = resultado_guardado["pagos_banco"]
metricas = resultado_guardado["metricas"]


if not isinstance(
    resultado_final,
    pd.DataFrame,
):

    st.error(
        "❌ El resultado de conciliación no es un DataFrame."
    )

    st.stop()


if not isinstance(
    metricas,
    dict,
):

    st.error(
        "❌ Las métricas de conciliación no son válidas."
    )

    st.stop()


# ============================================================
# MÉTRICAS
# ============================================================

estados = obtener_estado_normalizado(
    resultado_final
)

cantidad_facturas = metricas.get(
    "cantidad_facturas",
    len(facturas)
    if isinstance(facturas, pd.DataFrame)
    else 0,
)

cantidad_pagos = metricas.get(
    "cantidad_pagos",
    len(pagos_banco)
    if isinstance(pagos_banco, pd.DataFrame)
    else 0,
)

cantidad_conciliados = metricas.get(
    "cantidad_conciliados",
    0,
)

cantidad_sin_factura = metricas.get(
    "cantidad_sin_factura",
    0,
)

total_facturado = metricas.get(
    "total_facturado",
    0,
)

total_pagos_banco = metricas.get(
    "total_pagos_banco",
    0,
)

total_conciliado = metricas.get(
    "total_conciliado",
    0,
)

total_sin_factura = metricas.get(
    "total_sin_factura",
    0,
)

diferencia = metricas.get(
    "diferencia",
    0,
)


# ============================================================
# ESTADO GENERAL
# ============================================================

st.html(
    """
    <div class="section-title">
        Estado de la conciliación
    </div>

    <div class="section-description">
        Resultado general del proceso de control.
    </div>
    """
)


if abs(float(diferencia)) < 0.01:

    st.html(
        f"""
        <div class="status-card">

            <div>

                <div class="status-main">
                    🟢 Conciliación correcta
                </div>

                <div class="status-detail">
                    No se detectaron diferencias
                    significativas en el proceso.
                </div>

            </div>

            <div class="status-amount">
                ${float(diferencia):,.2f}
            </div>

        </div>
        """
    )

else:

    st.html(
        f"""
        <div class="status-card status-warning">

            <div>

                <div class="status-main">
                    🟠 Existen diferencias
                </div>

                <div class="status-detail">
                    Revisá las operaciones pendientes
                    antes de cerrar la conciliación.
                </div>

            </div>

            <div class="status-amount">
                ${float(diferencia):,.2f}
            </div>

        </div>
        """
    )


# ============================================================
# RESUMEN DE REGISTROS
# ============================================================

st.html(
    """
    <div class="section-title">
        📦 Resumen de registros
    </div>

    <div class="section-description">
        Cantidad de operaciones involucradas
        en la conciliación.
    </div>
    """
)


col1, col2, col3, col4 = st.columns(4)

with col1:
    mostrar_tarjeta_kpi(
        "📄",
        "Facturas",
        f"{int(cantidad_facturas):,}",
    )

with col2:
    mostrar_tarjeta_kpi(
        "🏦",
        "Pagos bancarios",
        f"{int(cantidad_pagos):,}",
    )

with col3:
    mostrar_tarjeta_kpi(
        "✅",
        "Conciliados",
        f"{int(cantidad_conciliados):,}",
    )

with col4:
    mostrar_tarjeta_kpi(
        "⚠️",
        "Sin factura",
        f"{int(cantidad_sin_factura):,}",
    )


# ============================================================
# RESUMEN FINANCIERO
# ============================================================

st.html(
    """
    <div class="section-title">
        💰 Resumen financiero
    </div>

    <div class="section-description">
        Importes acumulados del proceso de conciliación.
    </div>
    """
)


col1, col2, col3, col4 = st.columns(4)

with col1:
    mostrar_tarjeta_kpi(
        "💰",
        "Total facturado",
        f"${float(total_facturado):,.2f}",
        "kpi-money",
    )

with col2:
    mostrar_tarjeta_kpi(
        "🏦",
        "Pagos bancarios",
        f"${float(total_pagos_banco):,.2f}",
        "kpi-money",
    )

with col3:
    mostrar_tarjeta_kpi(
        "✅",
        "Total conciliado",
        f"${float(total_conciliado):,.2f}",
        "kpi-money",
    )

with col4:
    mostrar_tarjeta_kpi(
        "⚠️",
        "Sin factura",
        f"${float(total_sin_factura):,.2f}",
        "kpi-money",
    )


# ============================================================
# NIVEL DE CONCILIACIÓN
# ============================================================

if cantidad_pagos:

    porcentaje = (
        float(cantidad_conciliados)
        / float(cantidad_pagos)
        * 100
    )

else:

    porcentaje = 0


porcentaje_visual = min(
    max(porcentaje, 0),
    100,
)


st.html(
    f"""
    <div class="section-title">
        📈 Nivel de conciliación
    </div>

    <div class="section-description">
        Porcentaje de pagos bancarios
        correctamente conciliados.
    </div>

    <div class="progress-card">

        <div class="progress-header">

            <div class="progress-title">
                Pagos conciliados
            </div>

            <div class="progress-value">
                {porcentaje:.2f}%
            </div>

        </div>

        <div class="progress-track">

            <div
                class="progress-fill"
                style="width:{porcentaje_visual:.2f}%"
            ></div>

        </div>

        <div class="progress-description">
            {porcentaje:.2f}% de los pagos bancarios
            fueron conciliados correctamente.
        </div>

    </div>
    """
)


# ============================================================
# DISTRIBUCIÓN POR ESTADO
# ============================================================

st.html(
    """
    <div class="section-title">
        📊 Distribución por estado
    </div>

    <div class="section-description">
        Visualizá cómo se distribuyen los registros
        según su estado.
    </div>
    """
)


if not estados.empty:

    conteo_estados = (
        estados
        .value_counts()
        .rename_axis("Estado")
        .reset_index(name="Cantidad")
    )

    conteo_estados["Porcentaje"] = (
        conteo_estados["Cantidad"]
        / len(estados)
        * 100
    )

    for _, fila in conteo_estados.iterrows():

        nombre_estado = str(
            fila["Estado"]
        )

        cantidad_estado = int(
            fila["Cantidad"]
        )

        porcentaje_estado = float(
            fila["Porcentaje"]
        )

        st.html(
            f"""
            <div class="distribution-card">

                <div class="distribution-top">

                    <div class="distribution-name">
                        {html.escape(nombre_estado)}
                    </div>

                    <div class="distribution-number">
                        {cantidad_estado:,}
                    </div>

                </div>

                <div class="distribution-bar">

                    <div
                        class="distribution-fill"
                        style="width:{min(max(porcentaje_estado, 0), 100):.2f}%"
                    ></div>

                </div>

                <div class="distribution-percent">
                    {porcentaje_estado:.2f}% del total
                </div>

            </div>
            """
        )

else:

    st.info(
        "No hay estados disponibles."
    )


# ============================================================
# FILTROS
# ============================================================

st.divider()

st.html(
    """
    <div class="section-title">
        🔍 Buscar y filtrar
    </div>

    <div class="section-description">
        Encontrá rápidamente una operación
        dentro de la conciliación.
    </div>
    """
)


st.markdown(
    '<div class="filter-box">',
    unsafe_allow_html=True,
)

col1, col2 = st.columns([2, 1])

with col1:

    texto_busqueda = st.text_input(
        "Buscar",
        placeholder=(
            "CUIT, razón social, comprobante, transacción..."
        ),
        key="conciliacion_busqueda",
    )

with col2:

    estados_disponibles = ["Todos"]

    if not estados.empty:

        estados_disponibles += sorted(
            [
                estado
                for estado in estados.unique()
                if estado
            ]
        )

    estado_seleccionado = st.selectbox(
        "Estado",
        estados_disponibles,
        key="conciliacion_estado",
    )


importes = convertir_importe_serie(
    resultado_final
)

if not importes.empty:

    importe_minimo_real = float(
        importes.min()
    )

    importe_maximo_real = float(
        importes.max()
    )

else:

    importe_minimo_real = 0.0
    importe_maximo_real = 0.0


col1, col2 = st.columns(2)

with col1:

    importe_minimo = st.number_input(
        "Importe mínimo",
        min_value=0.0,
        value=max(
            0.0,
            importe_minimo_real,
        ),
        step=1000.0,
        format="%.2f",
    )

with col2:

    importe_maximo = st.number_input(
        "Importe máximo",
        min_value=0.0,
        value=max(
            importe_minimo,
            importe_maximo_real,
        ),
        step=1000.0,
        format="%.2f",
    )

st.markdown(
    "</div>",
    unsafe_allow_html=True,
)


# ============================================================
# APLICAR FILTROS
# ============================================================

resultado_filtrado = filtrar_dataframe(
    resultado_final,
    texto=texto_busqueda,
    estado=estado_seleccionado,
    importe_minimo=importe_minimo,
    importe_maximo=importe_maximo,
)


# ============================================================
# RESULTADOS
# ============================================================

st.html(
    f"""
    <div class="section-title">
        📋 Resultados encontrados: {len(resultado_filtrado):,}
    </div>

    <div class="section-description">
        Mostrando las operaciones que coinciden
        con los filtros seleccionados.
    </div>
    """
)


if resultado_filtrado.empty:

    st.warning(
        "No se encontraron registros con los filtros seleccionados."
    )

else:

    mostrar_dataframe_responsive(
        resultado_filtrado,
        titulo_fila="Conciliación",
    )


# ============================================================
# EXCEPCIONES
# ============================================================

st.divider()

st.html(
    """
    <div class="section-title">
        🚨 Centro de excepciones
    </div>

    <div class="section-description">
        Operaciones que requieren atención o revisión.
    </div>
    """
)


pendientes = resultado_final[
    estados == "PENDIENTE REVISION"
].copy()

sin_factura = resultado_final[
    estados == "PAGO BANCO SIN FACTURA"
].copy()

impagas = resultado_final[
    estados == "IMPAGA"
].copy()


col1, col2, col3 = st.columns(3)

with col1:

    mostrar_tarjeta_kpi(
        "⚠️",
        "Pendientes revisión",
        f"{len(pendientes):,}",
    )

with col2:

    mostrar_tarjeta_kpi(
        "🏦",
        "Pagos sin factura",
        f"{len(sin_factura):,}",
    )

with col3:

    mostrar_tarjeta_kpi(
        "🔴",
        "Impagas",
        f"{len(impagas):,}",
    )


# ============================================================
# DETALLE EXCEPCIONES
# ============================================================

tab1, tab2, tab3 = st.tabs(
    [
        "⚠️ Pendientes",
        "🏦 Sin factura",
        "🔴 Impagas",
    ]
)


with tab1:

    if pendientes.empty:

        st.success(
            "No existen facturas pendientes de revisión."
        )

    else:

        mostrar_dataframe_responsive(
            pendientes,
            titulo_fila="Pendiente",
        )


with tab2:

    if sin_factura.empty:

        st.success(
            "No existen pagos bancarios sin factura."
        )

    else:

        mostrar_dataframe_responsive(
            sin_factura,
            titulo_fila="Pago sin factura",
        )


with tab3:

    if impagas.empty:

        st.success(
            "No existen facturas impagas."
        )

    else:

        mostrar_dataframe_responsive(
            impagas,
            titulo_fila="Factura impaga",
        )


# ============================================================
# EXPORTAR
# ============================================================

st.divider()

st.html(
    """
    <div class="section-title">
        📥 Exportar información
    </div>

    <div class="section-description">
        Descargá los resultados para continuar
        trabajando con ellos en Excel.
    </div>
    """
)


col1, col2 = st.columns(2)

with col1:

    excel_filtrado = generar_excel(
        resultado_filtrado
    )

    st.download_button(
        label="📊 Descargar resultado filtrado",
        data=excel_filtrado,
        file_name="conciliacion_filtrada.xlsx",
        mime=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        ),
        type="primary",
        width="stretch",
    )


with col2:

    excel_completo = generar_excel(
        resultado_final
    )

    st.download_button(
        label="📊 Descargar conciliación completa",
        data=excel_completo,
        file_name="conciliacion_completa.xlsx",
        mime=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        ),
        width="stretch",
    )


# ============================================================
# NAVEGACIÓN
# ============================================================

st.divider()

st.html(
    """
    <div class="section-title">
        🧭 Navegación
    </div>

    <div class="section-description">
        Continuá trabajando con tus conciliaciones.
    </div>
    """
)


col1, col2 = st.columns(2)

with col1:

    if st.button(
        "📁 Procesar nueva conciliación",
        width="stretch",
    ):

        st.switch_page(
            "pages/Procesar.py"
        )


with col2:

    if st.button(
        "📚 Ver historial",
        width="stretch",
    ):

        st.switch_page(
            "pages/Historial.py"
        )