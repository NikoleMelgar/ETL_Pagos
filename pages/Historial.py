
# ============================================================
# pages/Historial.py
# ============================================================

import json
import html
from pathlib import Path

import streamlit as st
import pandas as pd


# ============================================================
# CONFIGURACIÓN
# ============================================================

st.set_page_config(
    page_title="Historial",
    page_icon="📚",
    layout="wide",
)


# ============================================================
# RUTAS
# ============================================================

ROOT_DIR = Path(__file__).resolve().parent.parent

ARCHIVO_HISTORIAL = ROOT_DIR / "historial.json"
HISTORIAL_DIR = ROOT_DIR / "historial"


# ============================================================
# ESTILOS
# ============================================================

st.markdown(
    """
    <style>

    .block-container {
        max-width: 1450px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }

    /* ========================================================
       HERO
       ======================================================== */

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


    /* ========================================================
       KPI
       ======================================================== */

    .kpi-card {
        height: 100%;
        box-sizing: border-box;

        background: #ffffff;

        border: 1px solid #e5e7eb;
        border-radius: 18px;

        padding: 1.05rem 1.1rem;

        box-shadow:
            0 5px 18px rgba(15, 23, 42, 0.045);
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
        word-break: break-word;
    }

    .kpi-money {
        font-size: 1.15rem;
    }


    /* ========================================================
       TARJETA HISTORIAL
       ======================================================== */

    .historial-card {
        background: #ffffff;

        border: 1px solid #e5e7eb;
        border-radius: 18px;

        padding: 1.1rem;

        margin-bottom: 1rem;

        box-shadow:
            0 5px 18px rgba(15, 23, 42, 0.04);
    }

    .historial-card-title {
        color: #0f172a;
        font-size: 1rem;
        font-weight: 800;
    }

    .historial-card-date {
        color: #64748b;
        font-size: 0.82rem;
        margin-top: 0.2rem;
    }


    /* ========================================================
       RESPONSIVE
       ======================================================== */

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

        .kpi-card {
            margin-bottom: 0.65rem;
        }

        .kpi-value {
            font-size: 1.25rem;
        }

        .kpi-money {
            font-size: 1rem;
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


    @media (max-width: 480px) {

        .block-container {
            padding-left: 0.55rem;
            padding-right: 0.55rem;
        }

        .hero-title {
            font-size: 1.45rem;
        }

        .hero-description {
            font-size: 0.82rem;
        }

        .kpi-card {
            padding: 0.85rem;
        }

        .kpi-value {
            font-size: 1.05rem;
        }

        .kpi-money {
            font-size: 0.9rem;
        }
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# FUNCIONES
# ============================================================

def cargar_historial():

    if not ARCHIVO_HISTORIAL.exists():
        return []

    try:

        with open(
            ARCHIVO_HISTORIAL,
            "r",
            encoding="utf-8",
        ) as archivo:

            datos = json.load(archivo)

        if isinstance(datos, list):
            return datos

        return []

    except Exception as error:

        st.error(
            f"❌ Error leyendo historial.json: {error}"
        )

        return []


def guardar_historial(historial):

    try:

        with open(
            ARCHIVO_HISTORIAL,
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
            f"❌ No se pudo guardar historial.json: {error}"
        )

        return False


def obtener_entero(valor):

    try:
        return int(valor or 0)

    except (
        TypeError,
        ValueError,
    ):

        return 0


def obtener_decimal(valor):

    try:
        return float(valor or 0)

    except (
        TypeError,
        ValueError,
    ):

        return 0.0


def formatear_numero(valor):

    return f"{obtener_entero(valor):,}"


def formatear_dinero(valor):

    return f"${obtener_decimal(valor):,.2f}"


def obtener_diferencia(registro):

    return obtener_decimal(
        registro.get(
            "diferencia",
            0,
        )
    )


def conciliacion_correcta(registro):

    return abs(
        obtener_diferencia(registro)
    ) < 0.01


def obtener_ruta_excel(nombre_archivo):

    if not nombre_archivo:
        return None

    return (
        HISTORIAL_DIR
        / Path(str(nombre_archivo)).name
    )


def cargar_excel_historial(nombre_archivo):

    ruta_excel = obtener_ruta_excel(
        nombre_archivo
    )

    if ruta_excel is None:

        return (
            None,
            "No hay archivo asociado.",
        )

    if not ruta_excel.exists():

        return (
            None,
            "El Excel asociado ya no existe "
            "en la carpeta historial.",
        )

    try:

        hojas = pd.read_excel(
            ruta_excel,
            sheet_name=None,
        )

        return hojas, None

    except Exception as error:

        return (
            None,
            f"No se pudo leer el Excel: {error}",
        )


def eliminar_excel(nombre_archivo):

    if not nombre_archivo:
        return True

    ruta_excel = obtener_ruta_excel(
        nombre_archivo
    )

    if ruta_excel is None:
        return True

    try:

        if ruta_excel.exists():
            ruta_excel.unlink()

        return True

    except OSError as error:

        st.error(
            f"❌ No se pudo eliminar el Excel: {error}"
        )

        return False


def sincronizar_sesion_al_eliminar(
    nombre_excel,
):

    archivo_actual = st.session_state.get(
        "ultima_conciliacion_archivo"
    )

    if not archivo_actual:
        return

    if (
        Path(str(archivo_actual)).name
        != Path(str(nombre_excel)).name
    ):
        return

    claves = [
        "resultado",
        "ultimo_archivo_historial",
        "ultima_conciliacion_fecha",
        "ultima_conciliacion_archivo",
        "firma_archivos_procesados",
    ]

    for clave in claves:

        st.session_state.pop(
            clave,
            None,
        )


# ============================================================
# TARJETA KPI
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
# DETALLE EXCEL
# ============================================================

def mostrar_detalle_excel(
    nombre_excel,
    numero_conciliacion,
):

    hojas, error = cargar_excel_historial(
        nombre_excel
    )

    if error:

        st.warning(
            f"⚠️ {error}"
        )

        return

    if not hojas:

        st.info(
            "ℹ️ El Excel no contiene hojas con información."
        )

        return

    st.subheader(
        "🔎 Detalle de la conciliación"
    )

    st.caption(
        f"Conciliación #{numero_conciliacion} · "
        f"Archivo: {nombre_excel}"
    )

    if "Resumen" in hojas:

        st.markdown(
            "#### 📊 Resumen"
        )

        resumen_df = hojas["Resumen"]

        if not resumen_df.empty:

            st.dataframe(
                resumen_df,
                width="stretch",
                hide_index=True,
            )

        else:

            st.info(
                "La hoja Resumen está vacía."
            )

    nombres_preferidos = [
        "Control de pagos",
        "Conciliados",
        "Pendientes",
        "Sin factura",
        "Pagos bancarios",
    ]

    nombres_disponibles = [
        nombre
        for nombre in nombres_preferidos
        if nombre in hojas
    ]

    nombres_adicionales = [
        nombre
        for nombre in hojas
        if nombre not in nombres_preferidos
        and nombre != "Resumen"
    ]

    nombres_tabs = (
        nombres_disponibles
        + nombres_adicionales
    )

    if not nombres_tabs:
        return

    st.markdown(
        "#### 📋 Información detallada"
    )

    tabs = st.tabs(
        nombres_tabs
    )

    for tab, nombre_hoja in zip(
        tabs,
        nombres_tabs,
    ):

        with tab:

            dataframe = hojas[
                nombre_hoja
            ]

            st.caption(
                f"{len(dataframe):,} registro(s)"
            )

            if dataframe.empty:

                st.info(
                    "Esta sección no contiene registros."
                )

            else:

                st.dataframe(
                    dataframe,
                    width="stretch",
                    hide_index=True,
                )


# ============================================================
# ENCABEZADO
# ============================================================

st.html(
    """
    <div class="hero">

        <div class="hero-kicker">
            CONTROL FINANCIERO
        </div>

        <div class="hero-title">
            📚 Historial
        </div>

        <div class="hero-description">
            Consultá, descargá y administrá todas las
            conciliaciones realizadas.
        </div>

    </div>
    """
)


# ============================================================
# CARGAR HISTORIAL
# ============================================================

historial = cargar_historial()


# ============================================================
# SIN REGISTROS
# ============================================================

if not historial:

    st.info(
        "📂 Todavía no hay conciliaciones registradas."
    )

    st.write(
        "Procesá tus archivos desde **Procesar** "
        "para comenzar a generar historial."
    )

    st.stop()


# ============================================================
# RESUMEN GENERAL
# ============================================================

total_conciliaciones = len(historial)


total_facturas = sum(
    obtener_entero(
        registro.get(
            "cantidad_facturas",
            0,
        )
    )
    for registro in historial
)


total_pagos = sum(
    obtener_entero(
        registro.get(
            "cantidad_pagos",
            0,
        )
    )
    for registro in historial
)


total_conciliados = sum(
    obtener_entero(
        registro.get(
            "cantidad_conciliados",
            0,
        )
    )
    for registro in historial
)


total_sin_factura = sum(
    obtener_entero(
        registro.get(
            "cantidad_sin_factura",
            0,
        )
    )
    for registro in historial
)


total_facturado = sum(
    obtener_decimal(
        registro.get(
            "total_facturado",
            0,
        )
    )
    for registro in historial
)


total_pagos_banco = sum(
    obtener_decimal(
        registro.get(
            "total_pagos_banco",
            0,
        )
    )
    for registro in historial
)


diferencia_acumulada = sum(
    obtener_decimal(
        registro.get(
            "diferencia",
            0,
        )
    )
    for registro in historial
)


# ============================================================
# TÍTULO RESUMEN
# ============================================================

st.subheader(
    "📊 Resumen general"
)

st.caption(
    "Visión general de todas las conciliaciones registradas."
)


# ============================================================
# TARJETAS RESUMEN
# ============================================================

resumen = [

    (
        "📚",
        "Conciliaciones",
        formatear_numero(
            total_conciliaciones
        ),
    ),

    (
        "📄",
        "Facturas",
        formatear_numero(
            total_facturas
        ),
    ),

    (
        "🏦",
        "Pagos banco",
        formatear_numero(
            total_pagos
        ),
    ),

    (
        "✅",
        "Conciliados",
        formatear_numero(
            total_conciliados
        ),
    ),

    (
        "⚠️",
        "Sin factura",
        formatear_numero(
            total_sin_factura
        ),
    ),

    (
        "💰",
        "Total facturado",
        formatear_dinero(
            total_facturado
        ),
        "kpi-money",
    ),

    (
        "💳",
        "Pagos bancarios",
        formatear_dinero(
            total_pagos_banco
        ),
        "kpi-money",
    ),

    (
        "🔎",
        "Diferencia acumulada",
        formatear_dinero(
            diferencia_acumulada
        ),
        "kpi-money",
    ),
]


# ============================================================
# MOSTRAR RESUMEN
# ============================================================

for inicio in range(
    0,
    len(resumen),
    4,
):

    fila = resumen[
        inicio:inicio + 4
    ]

    columnas = st.columns(
        len(fila)
    )

    for columna, tarjeta in zip(
        columnas,
        fila,
    ):

        icono = tarjeta[0]
        etiqueta = tarjeta[1]
        valor = tarjeta[2]

        clase = ""

        if len(tarjeta) >= 4:
            clase = tarjeta[3]

        with columna:

            mostrar_tarjeta_kpi(
                icono,
                etiqueta,
                valor,
                clase,
            )


# ============================================================
# FILTROS
# ============================================================

st.divider()

st.subheader(
    "🔎 Buscar y filtrar"
)

st.caption(
    "Buscá una conciliación por fecha, número o nombre de Excel."
)


filtro_col1, filtro_col2, filtro_col3 = st.columns(
    [2, 1, 1]
)


with filtro_col1:

    busqueda = st.text_input(
        "Buscar",
        placeholder=(
            "Fecha, número o nombre de Excel..."
        ),
        key="historial_busqueda",
    )


with filtro_col2:

    filtro_estado = st.selectbox(
        "Estado",
        [
            "Todos",
            "Correctas",
            "Con diferencias",
        ],
        key="historial_estado",
    )


with filtro_col3:

    filtro_orden = st.selectbox(
        "Orden",
        [
            "Más recientes",
            "Más antiguas",
        ],
        key="historial_orden",
    )


# ============================================================
# FILTRAR
# ============================================================

historial_filtrado = []


for indice, registro in enumerate(
    historial
):

    texto_busqueda = (
        f"{registro.get('fecha', '')} "
        f"{registro.get('archivo_excel', '')} "
        f"{indice + 1}"
    ).lower()

    if busqueda:

        if busqueda.lower() not in texto_busqueda:
            continue

    correcta = conciliacion_correcta(
        registro
    )

    if (
        filtro_estado == "Correctas"
        and not correcta
    ):

        continue

    if (
        filtro_estado == "Con diferencias"
        and correcta
    ):

        continue

    historial_filtrado.append(
        (
            indice,
            registro,
        )
    )


if filtro_orden == "Más recientes":

    historial_filtrado = list(
        reversed(
            historial_filtrado
        )
    )


# ============================================================
# RESULTADO FILTROS
# ============================================================

st.caption(
    f"Mostrando "
    f"{len(historial_filtrado):,} "
    f"de "
    f"{len(historial):,} conciliaciones."
)


if not historial_filtrado:

    st.warning(
        "🔎 No se encontraron conciliaciones "
        "con los filtros seleccionados."
    )

    st.stop()


# ============================================================
# LISTADO
# ============================================================

st.divider()

st.subheader(
    "📋 Conciliaciones realizadas"
)


# ============================================================
# TARJETAS
# ============================================================

for indice_real, registro in historial_filtrado:

    fecha = registro.get(
        "fecha",
        "Sin fecha",
    )

    nombre_excel = registro.get(
        "archivo_excel",
        "",
    )

    diferencia = obtener_diferencia(
        registro
    )

    correcta = (
        abs(diferencia) < 0.01
    )

    numero = indice_real + 1


    # ========================================================
    # CONTENEDOR
    # ========================================================

    with st.container(
        border=True
    ):

        # ----------------------------------------------------
        # CABECERA
        # ----------------------------------------------------

        col_titulo, col_estado = st.columns(
            [4, 1]
        )

        with col_titulo:

            st.markdown(
                f"### 📊 Conciliación #{numero}"
            )

            st.caption(
                f"🕐 {fecha}"
            )

        with col_estado:

            if correcta:

                st.success(
                    "🟢 CORRECTA"
                )

            else:

                st.warning(
                    "🟠 CON DIFERENCIAS"
                )


        # ----------------------------------------------------
        # ESTADÍSTICAS
        # ----------------------------------------------------

        col1, col2, col3, col4 = st.columns(4)


        with col1:

            st.metric(
                "📄 Facturas",
                formatear_numero(
                    registro.get(
                        "cantidad_facturas",
                        0,
                    )
                ),
            )


        with col2:

            st.metric(
                "🏦 Pagos",
                formatear_numero(
                    registro.get(
                        "cantidad_pagos",
                        0,
                    )
                ),
            )


        with col3:

            st.metric(
                "✅ Conciliados",
                formatear_numero(
                    registro.get(
                        "cantidad_conciliados",
                        0,
                    )
                ),
            )


        with col4:

            st.metric(
                "⚠️ Sin factura",
                formatear_numero(
                    registro.get(
                        "cantidad_sin_factura",
                        0,
                    )
                ),
            )


        # ----------------------------------------------------
        # IMPORTES
        # ----------------------------------------------------

        st.markdown(
            "**💰 Importes**"
        )


        col1, col2, col3 = st.columns(3)


        with col1:

            st.metric(
                "Total facturado",
                formatear_dinero(
                    registro.get(
                        "total_facturado",
                        0,
                    )
                ),
            )


        with col2:

            st.metric(
                "Pagos bancarios",
                formatear_dinero(
                    registro.get(
                        "total_pagos_banco",
                        0,
                    )
                ),
            )


        with col3:

            st.metric(
                "Diferencia",
                formatear_dinero(
                    diferencia
                ),
            )


        # ----------------------------------------------------
        # ESTADO
        # ----------------------------------------------------

        if correcta:

            st.success(
                "🟢 Conciliación correcta — "
                f"Diferencia: {formatear_dinero(diferencia)}"
            )

        else:

            st.warning(
                "🟠 Existen diferencias — "
                f"Diferencia: {formatear_dinero(diferencia)}"
            )


        # ----------------------------------------------------
        # ARCHIVO
        # ----------------------------------------------------

        ruta_excel = obtener_ruta_excel(
            nombre_excel
        )


        if (
            nombre_excel
            and ruta_excel
            and ruta_excel.exists()
        ):

            try:

                with open(
                    ruta_excel,
                    "rb",
                ) as archivo:

                    contenido_excel = archivo.read()


                st.download_button(
                    label="📥 Descargar Excel",
                    data=contenido_excel,
                    file_name=ruta_excel.name,
                    mime=(
                        "application/vnd.openxmlformats-officedocument."
                        "spreadsheetml.sheet"
                    ),
                    key=(
                        f"download_historial_"
                        f"{indice_real}"
                    ),
                    width="stretch",
                )


            except OSError as error:

                st.error(
                    f"❌ No se pudo leer el Excel: {error}"
                )


        elif nombre_excel:

            st.warning(
                "⚠️ El registro existe, pero el Excel asociado "
                "ya no está en la carpeta historial."
            )

        else:

            st.info(
                "ℹ️ Esta conciliación no tiene "
                "un archivo Excel asociado."
            )


        # ----------------------------------------------------
        # ACCIONES
        # ----------------------------------------------------

        st.markdown(
            "**⚙️ Acciones**"
        )


        col_detalle, col_eliminar = st.columns(
            2
        )


        # ====================================================
        # DETALLE
        # ====================================================

        detalle_estado_key = (
            f"detalle_abierto_{indice_real}"
        )

        detalle_boton_key = (
            f"btn_detalle_{indice_real}"
        )


        with col_detalle:

            if st.button(
                (
                    "🔽 Ocultar detalle"
                    if st.session_state.get(
                        detalle_estado_key,
                        False,
                    )
                    else "🔍 Ver detalle"
                ),
                key=detalle_boton_key,
                width="stretch",
            ):

                st.session_state[
                    detalle_estado_key
                ] = not st.session_state.get(
                    detalle_estado_key,
                    False,
                )

                st.rerun()


        # ====================================================
        # MOSTRAR DETALLE
        # ====================================================

        if st.session_state.get(
            detalle_estado_key,
            False,
        ):

            st.divider()

            mostrar_detalle_excel(
                nombre_excel=nombre_excel,
                numero_conciliacion=numero,
            )


        # ====================================================
        # ELIMINAR
        # ====================================================

        confirmar_key = (
            f"confirmar_eliminar_{indice_real}"
        )


        with col_eliminar:

            if not st.session_state.get(
                confirmar_key,
                False,
            ):

                if st.button(
                    "🗑️ Eliminar conciliación",
                    key=(
                        f"eliminar_"
                        f"{indice_real}"
                    ),
                    width="stretch",
                ):

                    st.session_state[
                        confirmar_key
                    ] = True

                    st.rerun()


        # ====================================================
        # CONFIRMACIÓN
        # ====================================================

        if st.session_state.get(
            confirmar_key,
            False,
        ):

            st.warning(
                "⚠️ Esta acción eliminará el registro "
                "del historial y su Excel asociado."
            )


            col_confirmar, col_cancelar = st.columns(
                2
            )


            with col_confirmar:

                confirmar = st.button(
                    "✅ Sí, eliminar",
                    key=(
                        f"confirmar_si_"
                        f"{indice_real}"
                    ),
                    type="primary",
                    width="stretch",
                )


            with col_cancelar:

                cancelar = st.button(
                    "❌ Cancelar",
                    key=(
                        f"confirmar_no_"
                        f"{indice_real}"
                    ),
                    width="stretch",
                )


            if cancelar:

                st.session_state.pop(
                    confirmar_key,
                    None,
                )

                st.rerun()


            if confirmar:

                if not (
                    0
                    <= indice_real
                    < len(historial)
                ):

                    st.error(
                        "❌ No se encontró "
                        "la conciliación seleccionada."
                    )

                    st.stop()


                registro_eliminado = (
                    historial[
                        indice_real
                    ]
                )


                nombre_excel_eliminar = (
                    registro_eliminado.get(
                        "archivo_excel",
                        "",
                    )
                )


                # --------------------------------------------
                # ELIMINAR EXCEL
                # --------------------------------------------

                excel_eliminado = (
                    eliminar_excel(
                        nombre_excel_eliminar
                    )
                )


                if not excel_eliminado:
                    st.stop()


                # --------------------------------------------
                # ELIMINAR JSON
                # --------------------------------------------

                historial.pop(
                    indice_real
                )


                if guardar_historial(
                    historial
                ):

                    sincronizar_sesion_al_eliminar(
                        nombre_excel_eliminar
                    )


                    st.session_state.pop(
                        confirmar_key,
                        None,
                    )


                    st.success(
                        "✅ Conciliación eliminada "
                        "correctamente."
                    )


                    st.rerun()


# ============================================================
# INFORMACIÓN
# ============================================================

st.divider()

st.subheader(
    "ℹ️ Información sobre el historial"
)

st.write(
    "El historial almacena cada ejecución de conciliación."
)

st.write(
    "🔍 **Ver detalle:** permite consultar directamente "
    "la información guardada en el Excel de esa conciliación."
)

st.write(
    "📥 **Descargar:** permite recuperar el Excel "
    "generado durante esa conciliación."
)

st.write(
    "🗑️ **Eliminar:** elimina el registro de "
    "`historial.json` y el Excel asociado."
)

st.write(
    "🔒 Eliminar una conciliación no elimina clientes "
    "ni modifica `clientes.json`."
)


# ============================================================
# PIE
# ============================================================

st.caption(
    "Historial de conciliaciones · Sistema de conciliación"
)

