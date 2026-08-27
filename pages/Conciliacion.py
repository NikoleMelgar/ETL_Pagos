# ============================================================
# pages/Conciliacion.py
# ============================================================

from io import BytesIO

import streamlit as st
import pandas as pd

from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


# ============================================================
# CONFIGURACIÓN
# ============================================================

st.set_page_config(
    page_title="Conciliación",
    page_icon="🔎",
    layout="wide",
)


# ============================================================
# ESTILOS
# ============================================================

st.markdown(
    """
    <style>

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    .titulo-principal {
        font-size: 2.4rem;
        font-weight: 750;
        margin-bottom: 0.2rem;
    }

    .subtitulo {
        color: #6b7280;
        font-size: 1rem;
        margin-bottom: 1.5rem;
    }

    .tarjeta {
        border: 1px solid #e5e7eb;
        border-radius: 12px;
        padding: 1rem;
        background: #ffffff;
        margin-bottom: 1rem;
    }

    .estado-ok {
        background-color: #f0fdf4;
        border: 1px solid #bbf7d0;
        border-radius: 12px;
        padding: 1rem;
        color: #166534;
        margin: 1rem 0;
    }

    .estado-alerta {
        background-color: #fffbeb;
        border: 1px solid #fde68a;
        border-radius: 12px;
        padding: 1rem;
        color: #92400e;
        margin: 1rem 0;
    }

    .estado-error {
        background-color: #fef2f2;
        border: 1px solid #fecaca;
        border-radius: 12px;
        padding: 1rem;
        color: #991b1b;
        margin: 1rem 0;
    }

    .seccion {
        margin-top: 1.5rem;
        margin-bottom: 0.75rem;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# FUNCIONES
# ============================================================

def obtener_estado_normalizado(df):
    """
    Devuelve la columna Estado normalizada.
    """

    if df is None or not isinstance(df, pd.DataFrame):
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


def convertir_importe_serie(df):
    """
    Busca una columna de importe utilizable.
    Prioridad:
    Total -> Importe -> columnas que contengan importe.
    """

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

            serie = pd.to_numeric(
                df[columna],
                errors="coerce",
            ).fillna(0)

            return serie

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
    """
    Aplica filtros sobre el resultado.
    """

    if dataframe is None or not isinstance(
        dataframe,
        pd.DataFrame,
    ):

        return pd.DataFrame()

    resultado = dataframe.copy()

    # --------------------------------------------------------
    # FILTRO ESTADO
    # --------------------------------------------------------

    if (
        estado != "Todos"
        and "Estado" in resultado.columns
    ):

        estados = obtener_estado_normalizado(
            resultado
        )

        resultado = resultado[
            estados == estado.upper()
        ].copy()

    # --------------------------------------------------------
    # FILTRO TEXTO
    # --------------------------------------------------------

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
                    | resultado[columna]
                    .astype(str)
                    .str.lower()
                    .str.contains(
                        texto,
                        na=False,
                    )
                )

            except Exception:
                pass

        resultado = resultado[
            mascara
        ].copy()

    # --------------------------------------------------------
    # FILTRO IMPORTE
    # --------------------------------------------------------

    importes = convertir_importe_serie(
        resultado
    )

    if importe_minimo is not None:

        resultado = resultado[
            importes >= importe_minimo
        ].copy()

        importes = convertir_importe_serie(
            resultado
        )

    if importe_maximo is not None:

        resultado = resultado[
            importes <= importe_maximo
        ].copy()

    return resultado


def generar_excel(
    dataframe,
):
    """
    Genera Excel para descarga.
    """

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

        worksheet = writer.book[
            "Conciliación"
        ]

        # ----------------------------------------------------
        # ENCABEZADO
        # ----------------------------------------------------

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

        # ----------------------------------------------------
        # FILTRO
        # ----------------------------------------------------

        if worksheet.max_row > 1:

            worksheet.auto_filter.ref = (
                f"A1:"
                f"{get_column_letter(worksheet.max_column)}"
                f"{worksheet.max_row}"
            )

        # ----------------------------------------------------
        # ANCHO DE COLUMNAS
        # ----------------------------------------------------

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

        # ----------------------------------------------------
        # FORMATOS
        # ----------------------------------------------------

        for numero_columna, nombre_columna in enumerate(
            dataframe.columns,
            start=1,
        ):

            nombre = (
                str(nombre_columna)
                .lower()
                .strip()
            )

            if "fecha" in nombre:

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
                    ).number_format = (
                        "$ #,##0.00"
                    )

    output.seek(0)

    return output.getvalue()


# ============================================================
# RECUPERAR RESULTADO
# ============================================================

resultado_guardado = st.session_state.get(
    "resultado",
    None,
)


# ============================================================
# TÍTULO
# ============================================================

st.markdown(
    '<div class="titulo-principal">'
    '🔎 Centro de conciliación'
    '</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="subtitulo">
        Analizá, filtrá y revisá en detalle el resultado
        de la conciliación de pagos.
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# VALIDAR EXISTENCIA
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


# ============================================================
# VALIDAR DICCIONARIO
# ============================================================

if not isinstance(
    resultado_guardado,
    dict,
):

    st.error(
        "❌ El resultado almacenado no tiene "
        "un formato válido."
    )

    st.stop()


# ============================================================
# VALIDAR CLAVES
# ============================================================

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
        "❌ Faltan datos necesarios para mostrar "
        "la conciliación."
    )

    st.write(
        "Claves faltantes:",
        faltantes,
    )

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


# ============================================================
# VALIDAR DATAFRAME
# ============================================================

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
# ESTADOS
# ============================================================

estados = obtener_estado_normalizado(
    resultado_final
)


# ============================================================
# MÉTRICAS
# ============================================================

cantidad_facturas = metricas.get(
    "cantidad_facturas",
    len(facturas)
    if isinstance(
        facturas,
        pd.DataFrame,
    )
    else 0,
)

cantidad_pagos = metricas.get(
    "cantidad_pagos",
    len(pagos_banco)
    if isinstance(
        pagos_banco,
        pd.DataFrame,
    )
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

st.subheader(
    "📊 Estado general"
)

if abs(float(diferencia)) < 0.01:

    st.markdown(
        f"""
        <div class="estado-ok">
            <strong>🟢 Conciliación correcta</strong><br>
            Los pagos bancarios están controlados.
            Diferencia:
            <strong>${float(diferencia):,.2f}</strong>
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
            <strong>${float(diferencia):,.2f}</strong>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# KPIs - CANTIDADES
# ============================================================

st.subheader(
    "📦 Indicadores de registros"
)

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        "📄 Facturas",
        f"{int(cantidad_facturas):,}",
    )

with col2:

    st.metric(
        "🏦 Pagos bancarios",
        f"{int(cantidad_pagos):,}",
    )

with col3:

    st.metric(
        "✅ Conciliados",
        f"{int(cantidad_conciliados):,}",
    )

with col4:

    st.metric(
        "⚠️ Sin factura",
        f"{int(cantidad_sin_factura):,}",
    )


# ============================================================
# KPIs - IMPORTES
# ============================================================

st.subheader(
    "💰 Indicadores financieros"
)

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        "Total facturado",
        f"${float(total_facturado):,.2f}",
    )

with col2:

    st.metric(
        "Total pagos banco",
        f"${float(total_pagos_banco):,.2f}",
    )

with col3:

    st.metric(
        "Total conciliado",
        f"${float(total_conciliado):,.2f}",
    )

with col4:

    st.metric(
        "Total sin factura",
        f"${float(total_sin_factura):,.2f}",
    )


# ============================================================
# PORCENTAJE CONCILIADO
# ============================================================

st.subheader(
    "📈 Nivel de conciliación"
)

if cantidad_pagos:

    porcentaje = (
        cantidad_conciliados
        / cantidad_pagos
        * 100
    )

else:

    porcentaje = 0


st.progress(
    min(
        max(
            float(porcentaje) / 100,
            0,
        ),
        1,
    )
)

st.caption(
    f"{float(porcentaje):.2f}% "
    "de los pagos bancarios fueron conciliados."
)


# ============================================================
# DISTRIBUCIÓN DE ESTADOS
# ============================================================

st.subheader(
    "📊 Distribución por estado"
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

    st.dataframe(
        conteo_estados,
        width="stretch",
        hide_index=True,
        column_config={
            "Porcentaje": st.column_config.NumberColumn(
                "Porcentaje",
                format="%.2f%%",
            ),
        },
    )

else:

    st.info(
        "No hay estados disponibles."
    )


# ============================================================
# CENTRO DE FILTROS
# ============================================================

st.divider()

st.header(
    "🔍 Buscar y filtrar"
)

col1, col2 = st.columns(
    [2, 1]
)

with col1:

    texto_busqueda = st.text_input(
        "Buscar",
        placeholder=(
            "CUIT, razón social, comprobante, "
            "transacción..."
        ),
        key="conciliacion_busqueda",
    )

with col2:

    estados_disponibles = [
        "Todos"
    ]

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


# ============================================================
# RANGO DE IMPORTES
# ============================================================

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
# RESULTADO DEL FILTRO
# ============================================================

st.subheader(
    f"📋 Resultados encontrados: "
    f"{len(resultado_filtrado):,}"
)

if resultado_filtrado.empty:

    st.warning(
        "No se encontraron registros con los filtros seleccionados."
    )

else:

    st.dataframe(
        resultado_filtrado,
        width="stretch",
        hide_index=True,
    )


# ============================================================
# EXCEPCIONES
# ============================================================

st.divider()

st.header(
    "🚨 Centro de excepciones"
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

    st.metric(
        "⚠️ Pendientes revisión",
        f"{len(pendientes):,}",
    )

with col2:

    st.metric(
        "🏦 Pagos sin factura",
        f"{len(sin_factura):,}",
    )

with col3:

    st.metric(
        "🔴 Impagas",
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

        st.dataframe(
            pendientes,
            width="stretch",
            hide_index=True,
        )


with tab2:

    if sin_factura.empty:

        st.success(
            "No existen pagos bancarios sin factura."
        )

    else:

        st.dataframe(
            sin_factura,
            width="stretch",
            hide_index=True,
        )


with tab3:

    if impagas.empty:

        st.success(
            "No existen facturas impagas."
        )

    else:

        st.dataframe(
            impagas,
            width="stretch",
            hide_index=True,
        )


# ============================================================
# DESCARGA
# ============================================================

st.divider()

st.header(
    "📥 Exportar información"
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

st.header(
    "🧭 Navegación"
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