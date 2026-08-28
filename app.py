# app.py — Dashboard profesional de conciliación


# ============================================================
# app.py
# DASHBOARD PRINCIPAL
# ============================================================

import json
from pathlib import Path
from datetime import datetime

import streamlit as st

from auth import proteger, cerrar_sesion

# ============================================================
# CONFIGURACIÓN
# ============================================================

st.set_page_config(
    page_title="Conciliación",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)




# ============================================================
# PROTEGER LA APLICACIÓN
# ============================================================

proteger()





# ============================================================
# RUTAS
# ============================================================

ROOT_DIR = Path(__file__).resolve().parent

ARCHIVO_HISTORIAL = ROOT_DIR / "historial.json"


# ============================================================
# HISTORIAL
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

    except Exception:

        return []


# ============================================================
# ESTILOS
# ============================================================

st.markdown(
    """
    <style>

    /* =====================================================
       GENERAL
       ===================================================== */

    .stApp {
        background-color: #f8fafc;
    }

    .block-container {
        max-width: 1450px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }


    /* =====================================================
       SIDEBAR
       ===================================================== */

    section[data-testid="stSidebar"] {
        background-color: #111827;
        border-right: 1px solid #1f2937;
    }

    section[data-testid="stSidebar"] > div {
        padding-top: 1.5rem;
    }

    section[data-testid="stSidebar"] * {
        color: #e5e7eb;
    }

    section[data-testid="stSidebar"] .stPageLink a {
        border-radius: 10px;
        padding: 0.65rem 0.8rem;
        margin-bottom: 0.25rem;
        transition: all 0.2s ease;
    }

    section[data-testid="stSidebar"] .stPageLink a:hover {
        background-color: #1f2937;
        color: white;
    }


    /* =====================================================
       MARCA
       ===================================================== */

  section[data-testid="stSidebar"] {
    background-color: #111827;
    border-right: 1px solid #1f2937;
}

section[data-testid="stSidebar"] > div {
    padding-top: 1.5rem;
}

section[data-testid="stSidebar"] * {
    color: #e5e7eb;
}

section[data-testid="stSidebar"] .stPageLink a {
    border-radius: 10px;
    padding: 0.65rem 0.8rem;
    margin-bottom: 0.25rem;
    transition: all 0.2s ease;
}

section[data-testid="stSidebar"] .stPageLink a:hover {
    background-color: #1f2937;
    color: white;
}


    /* =====================================================
       DASHBOARD
       ===================================================== */

    .dashboard-kicker {
        color: #2563eb;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        margin-bottom: 0.3rem;
    }

    .dashboard-title {
        font-size: 2.3rem;
        font-weight: 750;
        color: #111827;
        margin-bottom: 0.2rem;
    }

    .dashboard-description {
        color: #6b7280;
        font-size: 1rem;
        margin-bottom: 1.8rem;
    }


    /* =====================================================
       ÚLTIMA EJECUCIÓN
       ===================================================== */

    .last-run {
        background-color: white;
        border: 1px solid #e5e7eb;
        border-radius: 14px;
        padding: 1rem 1.2rem;
        margin-bottom: 2rem;
        box-shadow: 0 1px 2px rgba(0,0,0,0.03);
    }

    .last-run-title {
        color: #166534;
        font-size: 0.8rem;
        font-weight: 700;
        margin-bottom: 0.35rem;
    }

    .last-run-file {
        color: #111827;
        font-weight: 600;
        font-size: 0.95rem;
    }

    .last-run-date {
        color: #6b7280;
        font-size: 0.8rem;
        margin-top: 0.2rem;
    }


    /* =====================================================
       TÍTULOS
       ===================================================== */

    .section-title {
        color: #111827;
        font-size: 1.15rem;
        font-weight: 700;
        margin: 1.5rem 0 0.9rem 0;
    }


    /* =====================================================
       TARJETAS
       ===================================================== */

    .card {
        background-color: white;
        border: 1px solid #e5e7eb;
        border-radius: 14px;
        padding: 1.15rem;
        min-height: 145px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.03);
    }

    .card-label {
        color: #6b7280;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.04em;
        margin-bottom: 0.7rem;
    }

    .card-value {
        color: #111827;
        font-size: 1.9rem;
        font-weight: 750;
    }

    .card-description {
        color: #9ca3af;
        font-size: 0.78rem;
        margin-top: 0.35rem;
    }


    /* =====================================================
       FINANZAS
       ===================================================== */

    .financial-card {
        background-color: white;
        border: 1px solid #e5e7eb;
        border-radius: 14px;
        padding: 1.2rem;
        box-shadow: 0 1px 2px rgba(0,0,0,0.03);
    }

    .financial-label {
        color: #6b7280;
        font-size: 0.78rem;
        font-weight: 600;
    }

    .financial-value {
        color: #111827;
        font-size: 1.35rem;
        font-weight: 700;
        margin-top: 0.35rem;
    }


    /* =====================================================
       ESTADO
       ===================================================== */

    .status-ok {
        background-color: #f0fdf4;
        border: 1px solid #bbf7d0;
        border-radius: 14px;
        padding: 1.2rem;
    }

    .status-warning {
        background-color: #fffbeb;
        border: 1px solid #fde68a;
        border-radius: 14px;
        padding: 1.2rem;
    }

    .status-title {
        font-weight: 700;
        font-size: 1rem;
    }

    .status-text {
        margin-top: 0.4rem;
        font-size: 0.85rem;
        color: #4b5563;
    }


    /* =====================================================
       OCULTAR ELEMENTOS INNECESARIOS
       ===================================================== */

    #MainMenu {
        visibility: hidden;
    }

    footer {
        visibility: hidden;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# NAVEGACIÓN
# ============================================================

pg = st.navigation(
    [
        st.Page(
            "pages/Clientes.py",
            title="Clientes",
            icon="👥",
        ),
        st.Page(
            "pages/Conciliacion.py",
            title="Conciliación",
            icon="📊",
        ),
        st.Page(
            "pages/Historial.py",
            title="Historial",
            icon="📚",
        ),
        st.Page(
            "pages/Procesar.py",
            title="Procesar",
            icon="⚙️",
        ),
    ],
    position="sidebar",
)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        "## 📊 Conciliación"
    )

    st.caption(
        "Sistema de gestión de pagos"
    )

    st.divider()

    st.caption(
        "NAVEGACIÓN"
    )

    st.divider()

    st.caption(
        "Sistema de conciliación"
    )

    st.caption(
        "Control de facturación y "
        "pagos bancarios."
    )

    st.caption(
        "Dashboard v1.0"
    )


# ============================================================
# EJECUTAR PÁGINA
# ============================================================

pg.run()


# ============================================================
# DASHBOARD
#
# IMPORTANTE:
#
# El código siguiente solamente se ejecuta si esta página
# es el dashboard principal.
#
# ============================================================

if pg.url_path == "/":
    
    historial = cargar_historial()

    ultimo = (
        historial[-1]
        if historial
        else None
    )


    # ========================================================
    # ENCABEZADO
    # ========================================================

    st.markdown(
        '<div class="dashboard-kicker">PANEL DE CONTROL</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="dashboard-title">Dashboard</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="dashboard-description">
            Resumen general de facturación,
            pagos bancarios y conciliaciones.
        </div>
        """,
        unsafe_allow_html=True,
    )


    # ========================================================
    # ÚLTIMA CONCILIACIÓN
    # ========================================================

    if ultimo:

        fecha = ultimo.get(
            "fecha",
            "",
        )

        st.markdown(
            f"""
            <div class="last-run">

                <div class="last-run-title">
                    ✓ Última conciliación
                </div>

                <div class="last-run-file">
                    📊 Conciliación procesada
                </div>

                <div class="last-run-date">
                    Generada el {fecha}
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )

    else:

        st.info(
            "Todavía no se realizó ninguna conciliación."
        )


    # ========================================================
    # DATOS
    # ========================================================

    if ultimo:

        cantidad_facturas = int(
            ultimo.get(
                "cantidad_facturas",
                0,
            )
        )

        cantidad_pagos = int(
            ultimo.get(
                "cantidad_pagos",
                0,
            )
        )

        cantidad_conciliados = int(
            ultimo.get(
                "cantidad_conciliados",
                0,
            )
        )

        cantidad_sin_factura = int(
            ultimo.get(
                "cantidad_sin_factura",
                0,
            )
        )

        total_facturado = float(
            ultimo.get(
                "total_facturado",
                0,
            )
        )

        total_pagos = float(
            ultimo.get(
                "total_pagos_banco",
                0,
            )
        )

        total_conciliado = float(
            ultimo.get(
                "total_conciliado",
                0,
            )
        )

        total_sin_factura = float(
            ultimo.get(
                "total_sin_factura",
                0,
            )
        )

        diferencia = float(
            ultimo.get(
                "diferencia",
                0,
            )
        )

    else:

        cantidad_facturas = 0
        cantidad_pagos = 0
        cantidad_conciliados = 0
        cantidad_sin_factura = 0

        total_facturado = 0
        total_pagos = 0
        total_conciliado = 0
        total_sin_factura = 0

        diferencia = 0


    # ========================================================
    # RESUMEN DE REGISTROS
    # ========================================================

    st.markdown(
        '<div class="section-title">Resumen de registros</div>',
        unsafe_allow_html=True,
    )

    col1, col2, col3, col4 = st.columns(4)


    with col1:

        st.markdown(
            f"""
            <div class="card">

                <div class="card-label">
                    📄 FACTURAS
                </div>

                <div class="card-value">
                    {cantidad_facturas:,}
                </div>

                <div class="card-description">
                    Comprobantes procesados
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )


    with col2:

        st.markdown(
            f"""
            <div class="card">

                <div class="card-label">
                    🏦 PAGOS BANCARIOS
                </div>

                <div class="card-value">
                    {cantidad_pagos:,}
                </div>

                <div class="card-description">
                    Movimientos bancarios
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )


    with col3:

        st.markdown(
            f"""
            <div class="card">

                <div class="card-label">
                    ✓ CONCILIADOS
                </div>

                <div class="card-value">
                    {cantidad_conciliados:,}
                </div>

                <div class="card-description">
                    Pagos identificados
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )


    with col4:

        st.markdown(
            f"""
            <div class="card">

                <div class="card-label">
                    ⚠ SIN FACTURA
                </div>

                <div class="card-value">
                    {cantidad_sin_factura:,}
                </div>

                <div class="card-description">
                    Requieren revisión
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )


    # ========================================================
    # RESUMEN FINANCIERO
    # ========================================================

    st.markdown(
        '<div class="section-title">Resumen financiero</div>',
        unsafe_allow_html=True,
    )

    col1, col2, col3, col4 = st.columns(4)


    with col1:

        st.markdown(
            f"""
            <div class="financial-card">

                <div class="financial-label">
                    Total facturado
                </div>

                <div class="financial-value">
                    ${total_facturado:,.2f}
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )


    with col2:

        st.markdown(
            f"""
            <div class="financial-card">

                <div class="financial-label">
                    Pagos bancarios
                </div>

                <div class="financial-value">
                    ${total_pagos:,.2f}
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )


    with col3:

        st.markdown(
            f"""
            <div class="financial-card">

                <div class="financial-label">
                    Total conciliado
                </div>

                <div class="financial-value">
                    ${total_conciliado:,.2f}
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )


    with col4:

        st.markdown(
            f"""
            <div class="financial-card">

                <div class="financial-label">
                    Sin factura
                </div>

                <div class="financial-value">
                    ${total_sin_factura:,.2f}
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )


    # ========================================================
    # ESTADO
    # ========================================================

    st.markdown(
        '<div class="section-title">Estado de conciliación</div>',
        unsafe_allow_html=True,
    )


    if abs(diferencia) < 0.01:

        st.markdown(
            f"""
            <div class="status-ok">

                <div class="status-title">
                    🟢 Conciliación correcta
                </div>

                <div class="status-text">
                    No existen diferencias en los
                    movimientos bancarios.
                    <br>
                    Diferencia:
                    <strong>${diferencia:,.2f}</strong>
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )

    else:

        st.markdown(
            f"""
            <div class="status-warning">

                <div class="status-title">
                    🟠 Existen diferencias
                </div>

                <div class="status-text">
                    Se detectaron diferencias en
                    los movimientos bancarios.
                    <br>
                    Diferencia:
                    <strong>${diferencia:,.2f}</strong>
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )


    # ========================================================
    # INDICADORES
    # ========================================================

    st.markdown(
        '<div class="section-title">Indicadores</div>',
        unsafe_allow_html=True,
    )


    if cantidad_pagos > 0:

        porcentaje_conciliado = (
            cantidad_conciliados
            / cantidad_pagos
        ) * 100

        porcentaje_sin_factura = (
            cantidad_sin_factura
            / cantidad_pagos
        ) * 100

    else:

        porcentaje_conciliado = 0
        porcentaje_sin_factura = 0


    col1, col2 = st.columns(2)


    with col1:

        st.metric(
            "Porcentaje conciliado",
            f"{porcentaje_conciliado:.1f}%",
        )


    with col2:

        st.metric(
            "Porcentaje sin factura",
            f"{porcentaje_sin_factura:.1f}%",
        )


    # ========================================================
    # ACCIONES
    # ========================================================

    st.markdown(
        '<div class="section-title">Acciones</div>',
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)


    with col1:

        if st.button(
            "⚙️ Procesar archivos",
            use_container_width=True,
        ):

            st.switch_page(
                "pages/Procesar.py"
            )


    with col2:

        if st.button(
            "📚 Ver historial",
            use_container_width=True,
        ):

            st.switch_page(
                "pages/Historial.py"
            )


    with col3:

        if st.button(
            "👥 Clientes",
            use_container_width=True,
        ):

            st.switch_page(
                "pages/Clientes.py"
            )


# ============================================================
# CERRAR SESIÓN
# ============================================================

st.divider()

if st.button(
    "🚪 Cerrar sesión",
    use_container_width=True,
):
    cerrar_sesion()
