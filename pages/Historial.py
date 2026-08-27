# ============================================================
# pages/Historial.py
# ============================================================

import json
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
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1400px;
    }

    .page-kicker {
        color: #64748b;
        font-size: 0.82rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        margin-bottom: 0.25rem;
    }

    .page-title {
        color: #0f172a;
        font-size: 2.25rem;
        font-weight: 750;
        margin-bottom: 0.25rem;
    }

    .page-description {
        color: #64748b;
        font-size: 1rem;
        margin-bottom: 1.5rem;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# CARGAR HISTORIAL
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


# ============================================================
# GUARDAR HISTORIAL
# ============================================================

def guardar_historial(
    historial,
):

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


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def obtener_entero(
    valor,
):

    try:

        return int(
            valor or 0
        )

    except (
        TypeError,
        ValueError,
    ):

        return 0


def obtener_decimal(
    valor,
):

    try:

        return float(
            valor or 0
        )

    except (
        TypeError,
        ValueError,
    ):

        return 0.0


def formatear_dinero(
    valor,
):

    return (
        f"${obtener_decimal(valor):,.2f}"
    )


# ============================================================
# ELIMINAR EXCEL
# ============================================================

def eliminar_excel(
    nombre_archivo,
):

    if not nombre_archivo:
        return True

    ruta_excel = (
        HISTORIAL_DIR
        / Path(nombre_archivo).name
    )

    try:

        if ruta_excel.exists():

            ruta_excel.unlink()

        return True

    except OSError as error:

        st.error(
            f"❌ No se pudo eliminar el Excel: {error}"
        )

        return False


# ============================================================
# TÍTULO
# ============================================================

st.markdown(
    """
    <div class="page-kicker">
        CONTROL
    </div>

    <div class="page-title">
        📚 Historial
    </div>

    <div class="page-description">
        Registro de las conciliaciones ejecutadas.
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# CARGAR
# ============================================================

historial = cargar_historial()


# ============================================================
# SIN REGISTROS
# ============================================================

if not historial:

    st.info(
        "📂 Todavía no hay conciliaciones."
    )

    st.write(
        "Procesá tus archivos de facturación "
        "y pagos bancarios desde **Procesar** "
        "para comenzar."
    )

    st.stop()


# ============================================================
# CANTIDAD
# ============================================================

st.success(
    f"📚 Se encontraron "
    f"{len(historial)} conciliación(es)."
)


# ============================================================
# RESUMEN
# ============================================================

st.subheader(
    "📊 Resumen"
)

col1, col2, col3, col4 = st.columns(4)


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


with col1:

    st.metric(
        "📄 Facturas",
        f"{total_facturas:,}",
    )


with col2:

    st.metric(
        "🏦 Pagos",
        f"{total_pagos:,}",
    )


with col3:

    st.metric(
        "✅ Conciliados",
        f"{total_conciliados:,}",
    )


with col4:

    st.metric(
        "⚠️ Sin factura",
        f"{total_sin_factura:,}",
    )


# ============================================================
# TABLA
# ============================================================

st.divider()

st.subheader(
    "📋 Conciliaciones realizadas"
)


filas = []


for indice, registro in reversed(
    list(
        enumerate(historial)
    )
):

    filas.append(
        {
            "N°": indice + 1,

            "Fecha": registro.get(
                "fecha",
                "",
            ),

            "Facturas": obtener_entero(
                registro.get(
                    "cantidad_facturas",
                    0,
                )
            ),

            "Pagos": obtener_entero(
                registro.get(
                    "cantidad_pagos",
                    0,
                )
            ),

            "Conciliados": obtener_entero(
                registro.get(
                    "cantidad_conciliados",
                    0,
                )
            ),

            "Sin factura": obtener_entero(
                registro.get(
                    "cantidad_sin_factura",
                    0,
                )
            ),

            "Total facturado": obtener_decimal(
                registro.get(
                    "total_facturado",
                    0,
                )
            ),

            "Pagos banco": obtener_decimal(
                registro.get(
                    "total_pagos_banco",
                    0,
                )
            ),

            "Total conciliado": obtener_decimal(
                registro.get(
                    "total_conciliado",
                    0,
                )
            ),

            "Sin factura $": obtener_decimal(
                registro.get(
                    "total_sin_factura",
                    0,
                )
            ),

            "Diferencia": obtener_decimal(
                registro.get(
                    "diferencia",
                    0,
                )
            ),
        }
    )


df = pd.DataFrame(
    filas
)


# ============================================================
# FORMATO TABLA
# ============================================================

columnas_moneda = [
    "Total facturado",
    "Pagos banco",
    "Total conciliado",
    "Sin factura $",
    "Diferencia",
]


for columna in columnas_moneda:

    if columna in df.columns:

        df[columna] = df[columna].apply(
            formatear_dinero
        )


st.dataframe(
    df,
    width="stretch",
    hide_index=True,
)


# ============================================================
# DETALLE
# ============================================================

st.divider()

st.subheader(
    "🔎 Detalle de conciliaciones"
)


historial_invertido = list(
    reversed(
        list(
            enumerate(historial)
        )
    )
)


for numero_visual, (
    indice_real,
    registro,
) in enumerate(
    historial_invertido,
    start=1,
):

    fecha = registro.get(
        "fecha",
        "Sin fecha",
    )

    nombre_excel = registro.get(
        "archivo_excel",
        "",
    )

    with st.expander(
        f"📊 Conciliación #{indice_real + 1} — {fecha}",
        expanded=(
            numero_visual == 1
        ),
    ):

        # ----------------------------------------------------
        # MÉTRICAS
        # ----------------------------------------------------

        col1, col2, col3, col4 = st.columns(4)

        with col1:

            st.metric(
                "📄 Facturas",
                f"{obtener_entero(registro.get('cantidad_facturas', 0)):,}",
            )

        with col2:

            st.metric(
                "🏦 Pagos",
                f"{obtener_entero(registro.get('cantidad_pagos', 0)):,}",
            )

        with col3:

            st.metric(
                "✅ Conciliados",
                f"{obtener_entero(registro.get('cantidad_conciliados', 0)):,}",
            )

        with col4:

            st.metric(
                "⚠️ Sin factura",
                f"{obtener_entero(registro.get('cantidad_sin_factura', 0)):,}",
            )

        st.divider()

        # ----------------------------------------------------
        # IMPORTES
        # ----------------------------------------------------

        col1, col2 = st.columns(2)

        with col1:

            st.write(
                "💰 **Total facturado:** "
                + formatear_dinero(
                    registro.get(
                        "total_facturado",
                        0,
                    )
                )
            )

            st.write(
                "🏦 **Pagos bancarios:** "
                + formatear_dinero(
                    registro.get(
                        "total_pagos_banco",
                        0,
                    )
                )
            )

            st.write(
                "✅ **Total conciliado:** "
                + formatear_dinero(
                    registro.get(
                        "total_conciliado",
                        0,
                    )
                )
            )

        with col2:

            st.write(
                "⚠️ **Sin factura:** "
                + formatear_dinero(
                    registro.get(
                        "total_sin_factura",
                        0,
                    )
                )
            )

            st.write(
                "🔎 **Diferencia:** "
                + formatear_dinero(
                    registro.get(
                        "diferencia",
                        0,
                    )
                )
            )

        diferencia = obtener_decimal(
            registro.get(
                "diferencia",
                0,
            )
        )

        if abs(diferencia) < 0.01:

            st.success(
                "🟢 Conciliación correcta — "
                f"Diferencia: {formatear_dinero(diferencia)}"
            )

        else:

            st.warning(
                "🟠 Existen diferencias — "
                f"Diferencia: {formatear_dinero(diferencia)}"
            )

        st.divider()

        # ----------------------------------------------------
        # DESCARGAR EXCEL
        # ----------------------------------------------------

        st.markdown(
            "### 📥 Archivo de conciliación"
        )

        if nombre_excel:

            ruta_excel = (
                HISTORIAL_DIR
                / Path(nombre_excel).name
            )

            if ruta_excel.exists():

                try:

                    with open(
                        ruta_excel,
                        "rb",
                    ) as archivo:

                        contenido_excel = (
                            archivo.read()
                        )

                    st.download_button(
                        label="📊 Descargar Excel",
                        data=contenido_excel,
                        file_name=ruta_excel.name,
                        mime=(
                            "application/vnd.openxmlformats-officedocument."
                            "spreadsheetml.sheet"
                        ),
                        key=(
                            f"descargar_excel_"
                            f"{indice_real}"
                        ),
                        width="stretch",
                    )

                except OSError as error:

                    st.error(
                        f"❌ No se pudo leer el Excel: {error}"
                    )

            else:

                st.warning(
                    "⚠️ El registro existe, pero "
                    "el archivo Excel ya no se encuentra "
                    "en la carpeta historial."
                )

        else:

            st.info(
                "ℹ️ Esta conciliación fue creada "
                "antes de implementar el guardado "
                "del archivo asociado."
            )

        st.divider()

        # ----------------------------------------------------
        # ELIMINAR
        # ----------------------------------------------------

        st.markdown(
            "### 🗑️ Eliminar conciliación"
        )

        st.caption(
            "Esta acción elimina el registro del historial "
            "y su Excel asociado. No elimina clientes ni "
            "modifica clientes.json."
        )

        confirmar_key = (
            f"confirmar_eliminar_{indice_real}"
        )

        if not st.session_state.get(
            confirmar_key,
            False,
        ):

            if st.button(
                "🗑️ Eliminar esta conciliación",
                key=f"eliminar_{indice_real}",
                type="secondary",
                width="stretch",
            ):

                st.session_state[
                    confirmar_key
                ] = True

                st.rerun()

        else:

            st.warning(
                "⚠️ ¿Estás seguro de que querés "
                "eliminar esta conciliación?"
            )

            col_confirmar, col_cancelar = st.columns(2)

            with col_confirmar:

                confirmar = st.button(
                    "✅ Sí, eliminar",
                    key=f"confirmar_si_{indice_real}",
                    type="primary",
                    width="stretch",
                )

            with col_cancelar:

                cancelar = st.button(
                    "❌ Cancelar",
                    key=f"confirmar_no_{indice_real}",
                    width="stretch",
                )

            if cancelar:

                st.session_state.pop(
                    confirmar_key,
                    None,
                )

                st.rerun()

            if confirmar:

                if (
                    0
                    <= indice_real
                    < len(historial)
                ):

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

                    # ----------------------------------------
                    # Eliminar Excel
                    # ----------------------------------------

                    excel_eliminado = (
                        eliminar_excel(
                            nombre_excel_eliminar
                        )
                    )

                    if not excel_eliminado:

                        st.stop()

                    # ----------------------------------------
                    # Eliminar registro JSON
                    # ----------------------------------------

                    historial.pop(
                        indice_real
                    )

                    if guardar_historial(
                        historial
                    ):

                        # ------------------------------------------------
                        # SINCRONIZAR RESULTADO ACTUAL
                        # ------------------------------------------------
                        # Si se eliminó la conciliación que estaba
                        # alimentando Procesar/Clientes, limpiamos la
                        # sesión para que no queden datos viejos.
                        archivo_actual = st.session_state.get(
                            "ultima_conciliacion_archivo"
                        )

                        if (
                            archivo_actual
                            and Path(str(archivo_actual)).name
                            == Path(str(nombre_excel_eliminar)).name
                        ):
                            for clave in [
                                "resultado",
                                "ultimo_archivo_historial",
                                "ultima_conciliacion_fecha",
                                "ultima_conciliacion_archivo",
                                "firma_archivos_procesados",
                            ]:
                                st.session_state.pop(
                                    clave,
                                    None,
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

                else:

                    st.error(
                        "❌ No se pudo encontrar "
                        "la conciliación seleccionada."
                    )


# ============================================================
# INFORMACIÓN
# ============================================================

st.divider()

st.info(
    "💡 Eliminar una conciliación elimina su registro "
    "del historial y el Excel asociado. No elimina "
    "clientes ni modifica clientes.json."
)


# ============================================================
# FINAL
# ============================================================

st.divider()

st.caption(
    "Historial de conciliaciones · Sistema de conciliación"
)