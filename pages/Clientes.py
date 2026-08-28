
# ============================================================
# pages/Clientes.py
# ============================================================

import sys
import json
import html
import re
from pathlib import Path
from datetime import datetime

import streamlit as st
import pandas as pd

from auth import proteger

# ============================================================
# RUTA DEL PROYECTO
# ============================================================

ROOT_DIR = Path(__file__).resolve().parent.parent

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


# ============================================================
# ARCHIVOS / CARPETAS
# ============================================================

ARCHIVO_CLIENTES = ROOT_DIR / "clientes.json"

HISTORIAL_DIR = ROOT_DIR / "historial"

HISTORIAL_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


# ============================================================
# CONFIGURACIÓN
# ============================================================

st.set_page_config(
    page_title="Clientes",
    page_icon="👥",
    layout="wide",
)

# ============================================================
# SEGURIDAD
# ============================================================

proteger()

# ============================================================
# ESTILOS
# ============================================================

st.markdown(
    """
    <style>

    /* =====================================================
       CONTENEDOR PRINCIPAL
       ===================================================== */

    .block-container {
        max-width: 1450px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
        padding-left: 0.75rem;
        padding-right: 0.75rem;
    }


    /* =====================================================
       HERO
       ===================================================== */

    .clientes-hero {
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

    .clientes-kicker {
        color: #64748b;
        font-size: 0.72rem;
        font-weight: 800;
        letter-spacing: 0.12em;
        margin-bottom: 0.35rem;
    }

    .clientes-title {
        color: #0f172a;
        font-size: 2.25rem;
        font-weight: 800;
        line-height: 1.15;
        margin-bottom: 0.45rem;

        white-space: normal;
        overflow: visible;
        word-break: normal;
        overflow-wrap: break-word;
    }

    .clientes-description {
        color: #64748b;
        font-size: 0.98rem;
        line-height: 1.55;
        max-width: 850px;
    }


    /* =====================================================
       TÍTULOS
       ===================================================== */

    .section-title {
        font-size: 1.35rem;
        font-weight: 750;
        color: #111827;
        margin-top: 1.7rem;
        margin-bottom: 0.15rem;
        line-height: 1.3;

        white-space: normal;
        overflow: visible;
        overflow-wrap: anywhere;
    }

    .section-description {
        color: #64748b;
        font-size: 0.88rem;
        line-height: 1.5;
        margin-bottom: 1rem;

        white-space: normal;
        overflow-wrap: anywhere;
    }


    /* =====================================================
       TARJETAS KPI
       ===================================================== */

    .cliente-kpi {
        height: 100%;
        box-sizing: border-box;

        background: #ffffff;

        border: 1px solid #e5e7eb;
        border-radius: 18px;

        padding: 1.05rem 1.1rem;

        box-shadow:
            0 5px 18px rgba(15, 23, 42, 0.045);
    }

    .cliente-kpi-icon {
        font-size: 1.35rem;
        line-height: 1.2;
        margin-bottom: 0.45rem;
    }

    .cliente-kpi-label {
        color: #64748b;
        font-size: 0.72rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.035em;
        margin-bottom: 0.25rem;
        line-height: 1.3;

        white-space: normal;
        overflow: visible;
        overflow-wrap: anywhere;
        word-break: normal;
    }

    .cliente-kpi-value {
        color: #0f172a;
        font-size: 1.35rem;
        font-weight: 800;
        line-height: 1.25;

        white-space: normal;
        overflow: visible;
        overflow-wrap: anywhere;
        word-break: break-word;
    }


    /* =====================================================
       TARJETAS DE CLIENTES
       ===================================================== */

    .cliente-card {
        background: #ffffff;

        border: 1px solid #e5e7eb;
        border-radius: 18px;

        padding: 1.15rem;

        margin-bottom: 1rem;

        box-shadow:
            0 5px 18px rgba(15, 23, 42, 0.04);
    }

    .cliente-card-title {
        color: #0f172a;
        font-size: 1.08rem;
        font-weight: 800;
        line-height: 1.3;

        white-space: normal;
        overflow: visible;
        overflow-wrap: anywhere;
        word-break: normal;
    }

    .cliente-card-cuit {
        color: #64748b;
        font-size: 0.86rem;
        margin-top: 0.2rem;

        white-space: normal;
        overflow-wrap: anywhere;
    }


    /* =====================================================
       DATOS
       ===================================================== */

    .dato-label {
        color: #64748b;
        font-size: 0.72rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }

    .dato-valor {
        color: #0f172a;
        font-size: 1rem;
        font-weight: 700;

        white-space: normal;
        overflow-wrap: anywhere;
    }


    /* =====================================================
       BOTONES
       ===================================================== */

    .stButton > button,
    .stDownloadButton > button {
        width: 100%;
        min-height: 2.8rem;

        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;

        line-height: 1.25 !important;
    }


    /* =====================================================
       MÉTRICAS NATIVAS
       ===================================================== */

    div[data-testid="stMetric"] {
        min-width: 0 !important;
        overflow: visible !important;
    }

    div[data-testid="stMetricLabel"] {
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
    }

    div[data-testid="stMetricLabel"] p {
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
        line-height: 1.25 !important;
    }

    div[data-testid="stMetricValue"] {
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
        word-break: break-word !important;
    }


    /* =====================================================
       RESPONSIVE
       ===================================================== */

    @media (max-width: 768px) {

        .block-container {
            padding-top: 0.75rem;
            padding-left: 0.65rem;
            padding-right: 0.65rem;
            padding-bottom: 2rem;
        }


        /* -------------------------------------------------
           HERO
           ------------------------------------------------- */

        .clientes-hero {
            padding: 1.25rem;
            border-radius: 18px;
        }

        .clientes-kicker {
            font-size: 0.68rem;
        }

        .clientes-title {
            font-size: 1.65rem;
            line-height: 1.25;

            white-space: normal !important;
            overflow: visible !important;
            overflow-wrap: anywhere !important;
            word-break: normal !important;
        }

        .clientes-description {
            font-size: 0.86rem;
            line-height: 1.5;
        }


        /* -------------------------------------------------
           TÍTULOS
           ------------------------------------------------- */

        .section-title {
            font-size: 1.15rem;

            white-space: normal !important;
            overflow: visible !important;
            overflow-wrap: anywhere !important;
        }

        .section-description {
            font-size: 0.82rem;
        }


        /* -------------------------------------------------
           KPI
           ------------------------------------------------- */

        .cliente-kpi {
            margin-bottom: 0.65rem;
            padding: 0.9rem;
        }

        .cliente-kpi-icon {
            font-size: 1.15rem;
        }

        .cliente-kpi-label {
            font-size: 0.68rem;

            white-space: normal !important;
            overflow: visible !important;
            overflow-wrap: anywhere !important;
        }

        .cliente-kpi-value {
            font-size: 1.15rem;

            white-space: normal !important;
            overflow: visible !important;
            overflow-wrap: anywhere !important;
            word-break: break-word !important;
        }


        /* -------------------------------------------------
           TARJETAS
           ------------------------------------------------- */

        .cliente-card {
            padding: 0.9rem;
            border-radius: 16px;
        }

        .cliente-card-title {
            font-size: 1rem;
            line-height: 1.35;

            white-space: normal !important;
            overflow: visible !important;
            overflow-wrap: anywhere !important;
        }


        /* -------------------------------------------------
           COLUMNAS
           ------------------------------------------------- */

        div[data-testid="stHorizontalBlock"] {
            min-width: 0 !important;
        }

        div[data-testid="column"] {
            min-width: 0 !important;
            overflow: visible !important;
        }


        /* -------------------------------------------------
           BOTONES
           ------------------------------------------------- */

        .stButton > button,
        .stDownloadButton > button {
            width: 100% !important;
            min-height: 2.8rem !important;

            white-space: normal !important;
            overflow: visible !important;
            text-overflow: clip !important;

            padding-left: 0.35rem !important;
            padding-right: 0.35rem !important;

            line-height: 1.2 !important;
        }


        /* -------------------------------------------------
           INPUTS
           ------------------------------------------------- */

        input,
        textarea {
            font-size: 16px !important;
        }


        /* -------------------------------------------------
           DATAFRAME
           ------------------------------------------------- */

        div[data-testid="stDataFrame"] {
            width: 100% !important;
            max-width: 100% !important;
        }


        /* -------------------------------------------------
           ALERTAS
           ------------------------------------------------- */

        div[data-testid="stAlert"] {
            width: 100% !important;
            min-width: 0 !important;
            overflow-wrap: anywhere !important;
        }


        /* -------------------------------------------------
           CAPTIONS
           ------------------------------------------------- */

        .stCaption,
        [data-testid="stCaptionContainer"] {
            white-space: normal !important;
            overflow-wrap: anywhere !important;
        }

    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# FUNCIONES CLIENTES
# ============================================================

def cargar_clientes():

    if not ARCHIVO_CLIENTES.exists():
        return []

    try:

        with open(
            ARCHIVO_CLIENTES,
            "r",
            encoding="utf-8",
        ) as archivo:

            datos = json.load(archivo)

        if isinstance(datos, list):
            return datos

        if isinstance(datos, dict):

            clientes = datos.get("clientes")

            if isinstance(clientes, list):
                return clientes

        return []

    except (
        json.JSONDecodeError,
        OSError,
        TypeError,
        ValueError,
    ):

        return []


def guardar_clientes(clientes):

    try:

        with open(
            ARCHIVO_CLIENTES,
            "w",
            encoding="utf-8",
        ) as archivo:

            json.dump(
                clientes,
                archivo,
                ensure_ascii=False,
                indent=4,
            )

        return True

    except OSError as error:

        st.error(
            f"❌ No se pudo guardar clientes.json: {error}"
        )

        return False


def normalizar_cuit(cuit):

    if cuit is None:
        return ""

    return re.sub(
        r"\D",
        "",
        str(cuit),
    )


def formatear_cuit(cuit):

    cuit = normalizar_cuit(cuit)

    if len(cuit) != 11:
        return cuit

    return (
        f"{cuit[:2]}-"
        f"{cuit[2:10]}-"
        f"{cuit[10]}"
    )


def validar_cuit(cuit):

    cuit = normalizar_cuit(cuit)

    return len(cuit) == 11


def buscar_cliente_por_id(
    clientes,
    cliente_id,
):

    for cliente in clientes:

        if str(
            cliente.get("id")
        ) == str(cliente_id):

            return cliente

    return None


def existe_cuit(
    clientes,
    cuit,
    excluir_id=None,
):

    cuit_normalizado = normalizar_cuit(cuit)

    if not cuit_normalizado:
        return False

    for cliente in clientes:

        if excluir_id is not None:

            if str(
                cliente.get("id")
            ) == str(excluir_id):

                continue

        if normalizar_cuit(
            cliente.get("cuit", "")
        ) == cuit_normalizado:

            return True

    return False


def generar_id(clientes):

    if not clientes:
        return 1

    ids = []

    for cliente in clientes:

        try:

            ids.append(
                int(
                    cliente.get(
                        "id",
                        0,
                    )
                )
            )

        except (
            TypeError,
            ValueError,
        ):

            pass

    if not ids:
        return 1

    return max(ids) + 1


def fecha_actual():

    return datetime.now().strftime(
        "%d/%m/%Y %H:%M:%S"
    )


# ============================================================
# TARJETA KPI
# ============================================================

def mostrar_tarjeta_kpi(
    icono,
    etiqueta,
    valor,
):

    st.html(
        f"""
        <div class="cliente-kpi">

            <div class="cliente-kpi-icon">
                {html.escape(str(icono))}
            </div>

            <div class="cliente-kpi-label">
                {html.escape(str(etiqueta))}
            </div>

            <div class="cliente-kpi-value">
                {html.escape(str(valor))}
            </div>

        </div>
        """
    )


# ============================================================
# DATOS DEL ETL
# ============================================================

def obtener_resultado_procesado():

    resultado = st.session_state.get(
        "resultado"
    )

    if not isinstance(
        resultado,
        dict,
    ):

        return None

    return resultado


def obtener_facturas_desde_session():

    resultado = obtener_resultado_procesado()

    if resultado is None:
        return pd.DataFrame()

    facturas = resultado.get(
        "facturas"
    )

    if isinstance(
        facturas,
        pd.DataFrame,
    ):

        return facturas.copy()

    resultado_final = resultado.get(
        "resultado"
    )

    if isinstance(
        resultado_final,
        pd.DataFrame,
    ):

        return resultado_final.copy()

    return pd.DataFrame()


def obtener_facturas_procesadas():

    return obtener_facturas_desde_session()


# ============================================================
# ESTADO DE CUENTA
# ============================================================

def calcular_estado_cliente(
    cuit,
    facturas,
):

    cuit = normalizar_cuit(cuit)

    resultado = {
        "facturado": 0.0,
        "pagado": 0.0,
        "deuda": 0.0,
        "cantidad_facturas": 0,
        "cantidad_pendientes": 0,
    }

    if not cuit:
        return resultado

    if not isinstance(
        facturas,
        pd.DataFrame,
    ):
        return resultado

    if facturas.empty:
        return resultado

    columna_cuit = None

    for columna in facturas.columns:

        texto = str(
            columna
        ).strip().lower()

        if texto == "cuit":

            columna_cuit = columna
            break

    if columna_cuit is None:
        return resultado

    datos = facturas[
        facturas[columna_cuit]
        .apply(normalizar_cuit)
        .eq(cuit)
    ].copy()

    if datos.empty:
        return resultado

    columna_total = None

    for columna in datos.columns:

        texto = str(
            columna
        ).strip().lower()

        if texto in (
            "total",
            "importe",
            "importe factura",
        ):

            columna_total = columna
            break

    if columna_total is None:
        return resultado

    datos[columna_total] = pd.to_numeric(
        datos[columna_total],
        errors="coerce",
    ).fillna(0)

    resultado["cantidad_facturas"] = len(
        datos
    )

    resultado["facturado"] = float(
        datos[columna_total].sum()
    )

    columna_estado = None

    for columna in datos.columns:

        texto = str(
            columna
        ).strip().lower()

        if texto == "estado":

            columna_estado = columna
            break

    if columna_estado is None:

        resultado["deuda"] = (
            resultado["facturado"]
        )

        resultado["cantidad_pendientes"] = (
            len(datos)
        )

        return resultado

    estados = (
        datos[columna_estado]
        .astype(str)
        .str.strip()
        .str.upper()
    )

    estados_pagados = [
        "PAGADO BANCO",
        "PAGADO MANUAL",
        "PAGADO",
        "PAGADA",
        "CONCILIADO",
        "CONCILIADA",
    ]

    pagadas = datos[
        estados.isin(
            estados_pagados
        )
    ]

    estados_pendientes = [
        "IMPAGA",
        "PENDIENTE REVISION",
        "PENDIENTE",
        "IMPAGO",
        "SIN PAGAR",
    ]

    pendientes = datos[
        estados.isin(
            estados_pendientes
        )
    ]

    resultado["pagado"] = float(
        pagadas[columna_total].sum()
    )

    resultado["deuda"] = float(
        pendientes[columna_total].sum()
    )

    resultado["cantidad_pendientes"] = len(
        pendientes
    )

    if (
        resultado["deuda"] == 0
        and resultado["pagado"] < resultado["facturado"]
    ):

        diferencia = (
            resultado["facturado"]
            - resultado["pagado"]
        )

        if diferencia > 0.009:

            resultado["deuda"] = float(
                diferencia
            )

            resultado["cantidad_pendientes"] = (
                len(datos)
                - len(pagadas)
            )

    return resultado


# ============================================================
# CLIENTES DETECTADOS DESDE FACTURAS
# ============================================================

def obtener_clientes_desde_archivos(
    facturas,
):

    clientes_archivo = {}

    if not isinstance(
        facturas,
        pd.DataFrame,
    ):
        return clientes_archivo

    if facturas.empty:
        return clientes_archivo

    columna_cuit = None

    for columna in facturas.columns:

        texto = str(
            columna
        ).strip().lower()

        if texto == "cuit":

            columna_cuit = columna
            break

    if columna_cuit is None:
        return clientes_archivo

    columna_razon = None

    for columna in facturas.columns:

        texto = str(
            columna
        ).strip().lower()

        if texto in (
            "razon social",
            "razón social",
            "razon_social",
        ):

            columna_razon = columna
            break

    for _, fila in facturas.iterrows():

        cuit = normalizar_cuit(
            fila.get(
                columna_cuit,
                "",
            )
        )

        if not cuit:
            continue

        razon_social = ""

        if columna_razon is not None:

            razon_social = str(
                fila.get(
                    columna_razon,
                    "",
                )
                or ""
            ).strip()

        if not razon_social:

            razon_social = (
                "Cliente sin razón social"
            )

        if cuit not in clientes_archivo:

            clientes_archivo[cuit] = {
                "razon_social": razon_social,
                "cuit": cuit,
            }

    return clientes_archivo


# ============================================================
# DATOS CLIENTE
# ============================================================

def buscar_datos_cliente(
    cliente,
    facturas,
):

    cuit = normalizar_cuit(
        cliente.get(
            "cuit",
            "",
        )
    )

    return calcular_estado_cliente(
        cuit,
        facturas,
    )


# ============================================================
# FACTURAS DEL CLIENTE
# ============================================================

def obtener_facturas_cliente(
    cliente,
    facturas,
):

    if not isinstance(
        facturas,
        pd.DataFrame,
    ):
        return pd.DataFrame()

    if facturas.empty:
        return pd.DataFrame()

    cuit_cliente = normalizar_cuit(
        cliente.get(
            "cuit",
            "",
        )
    )

    if not cuit_cliente:
        return pd.DataFrame()

    columna_cuit = None

    for columna in facturas.columns:

        texto = str(
            columna
        ).strip().lower()

        if texto == "cuit":

            columna_cuit = columna
            break

    if columna_cuit is None:
        return pd.DataFrame()

    return facturas[
        facturas[columna_cuit]
        .apply(normalizar_cuit)
        .eq(cuit_cliente)
    ].copy()


# ============================================================
# CLIENTES EFECTIVOS
# ============================================================

def construir_clientes_efectivos(
    clientes,
    clientes_archivo,
):

    clientes_efectivos = []

    cuits_existentes = set()

    for cliente in clientes:

        cliente_copia = dict(cliente)

        cuit = normalizar_cuit(
            cliente_copia.get(
                "cuit",
                "",
            )
        )

        if cuit:
            cuits_existentes.add(cuit)

        clientes_efectivos.append(
            cliente_copia
        )

    for cuit, datos in clientes_archivo.items():

        if cuit in cuits_existentes:
            continue

        cliente_archivo = {

            "id": f"archivo_{cuit}",

            "razon_social":
                datos.get(
                    "razon_social",
                    "Cliente",
                ),

            "cuit": cuit,

            "email": "",

            "telefono": "",

            "direccion": "",

            "observaciones":
                "Cliente detectado automáticamente desde archivos de facturación.",

            "activo": True,

            "origen": "archivo",

            "fecha_alta": "",

            "fecha_modificacion": "",
        }

        clientes_efectivos.append(
            cliente_archivo
        )

    return clientes_efectivos


# ============================================================
# ACTUALIZAR CLIENTE
# ============================================================

def actualizar_cliente(
    clientes,
    cliente_id,
    razon_social,
    cuit,
    email,
    telefono,
    direccion,
    observaciones,
):

    cuit = normalizar_cuit(cuit)

    for item in clientes:

        if str(
            item.get("id")
        ) == str(cliente_id):

            item["razon_social"] = razon_social
            item["cuit"] = cuit
            item["email"] = email
            item["telefono"] = telefono
            item["direccion"] = direccion
            item["observaciones"] = observaciones

            item["fecha_modificacion"] = (
                fecha_actual()
            )

            return guardar_clientes(
                clientes
            )

    nuevo_cliente = {

        "id":
            generar_id(
                clientes
            ),

        "razon_social":
            razon_social,

        "cuit":
            cuit,

        "email":
            email,

        "telefono":
            telefono,

        "direccion":
            direccion,

        "observaciones":
            observaciones,

        "activo":
            True,

        "origen":
            "manual",

        "fecha_alta":
            fecha_actual(),

        "fecha_modificacion":
            fecha_actual(),
    }

    clientes.append(
        nuevo_cliente
    )

    return guardar_clientes(
        clientes
    )


# ============================================================
# ELIMINAR CLIENTE
# ============================================================

def eliminar_cliente(
    clientes,
    cliente_id,
):

    clientes_nuevos = []

    eliminado = False

    for cliente in clientes:

        if str(
            cliente.get("id")
        ) == str(cliente_id):

            eliminado = True
            continue

        clientes_nuevos.append(
            cliente
        )

    if not eliminado:
        return False

    return guardar_clientes(
        clientes_nuevos
    )


# ============================================================
# CABECERA
# ============================================================

st.html(
    """
    <div class="clientes-hero">

        <div class="clientes-kicker">
            GESTIÓN
        </div>

        <div class="clientes-title">
            👥 Clientes
        </div>

        <div class="clientes-description">
            Administrá clientes y consultá cuánto facturaron,
            cuánto pagaron y cuánto deben.
        </div>

    </div>
    """
)


# ============================================================
# CARGAR DATOS
# ============================================================

clientes = cargar_clientes()

facturas = obtener_facturas_procesadas()

clientes_archivo = (
    obtener_clientes_desde_archivos(
        facturas
    )
)

clientes_efectivos = (
    construir_clientes_efectivos(
        clientes,
        clientes_archivo,
    )
)


# ============================================================
# MÉTRICAS
# ============================================================

total_clientes = len(
    clientes_efectivos
)

clientes_activos = sum(
    1
    for cliente in clientes_efectivos
    if cliente.get(
        "activo",
        True,
    )
)

clientes_inactivos = (
    total_clientes
    - clientes_activos
)

total_deuda = 0.0

for cliente in clientes_efectivos:

    datos_estado = buscar_datos_cliente(
        cliente,
        facturas,
    )

    total_deuda += datos_estado[
        "deuda"
    ]


# ============================================================
# MÉTRICAS VISUALES
# ============================================================

col1, col2, col3, col4 = st.columns(4)

with col1:

    mostrar_tarjeta_kpi(
        "👥",
        "Total clientes",
        f"{total_clientes:,}",
    )

with col2:

    mostrar_tarjeta_kpi(
        "🟢",
        "Activos",
        f"{clientes_activos:,}",
    )

with col3:

    mostrar_tarjeta_kpi(
        "⚪",
        "Inactivos",
        f"{clientes_inactivos:,}",
    )

with col4:

    mostrar_tarjeta_kpi(
        "💰",
        "Total por cobrar",
        f"${total_deuda:,.2f}",
    )


st.divider()


# ============================================================
# TABS
# ============================================================

tab_nuevo, tab_lista = st.tabs(
    [
        "➕ Nuevo cliente",
        "👥 Clientes",
    ]
)


# ============================================================
# NUEVO CLIENTE
# ============================================================

with tab_nuevo:

    st.html(
        """
        <div class="section-title">
            ➕ Registrar nuevo cliente
        </div>

        <div class="section-description">
            Completá la información del cliente.
        </div>
        """
    )

    with st.form(
        "form_nuevo_cliente",
        clear_on_submit=True,
    ):

        col1, col2 = st.columns(2)

        with col1:

            razon_social_nueva = st.text_input(
                "Razón Social *",
                placeholder="Ej.: Empresa S.A.",
            )

            cuit_nuevo = st.text_input(
                "CUIT *",
                placeholder="Ej.: 30-53539410-1",
            )

            email_nuevo = st.text_input(
                "Email",
                placeholder="cliente@empresa.com",
            )

        with col2:

            telefono_nuevo = st.text_input(
                "Teléfono",
                placeholder="Ej.: 11-4567-8900",
            )

            direccion_nueva = st.text_input(
                "Dirección",
                placeholder="Ej.: Av. Siempre Viva 123",
            )

            observaciones_nuevas = st.text_area(
                "Observaciones",
                placeholder="Información adicional...",
                height=100,
            )

        guardar_nuevo = st.form_submit_button(
            "💾 Guardar cliente",
            type="primary",
            use_container_width=True,
        )

    if guardar_nuevo:

        errores = []

        razon_social_nueva = (
            razon_social_nueva.strip()
        )

        cuit_nuevo = normalizar_cuit(
            cuit_nuevo
        )

        email_nuevo = email_nuevo.strip()
        telefono_nuevo = telefono_nuevo.strip()
        direccion_nueva = direccion_nueva.strip()
        observaciones_nuevas = observaciones_nuevas.strip()

        if not razon_social_nueva:

            errores.append(
                "La Razón Social es obligatoria."
            )

        if not validar_cuit(
            cuit_nuevo
        ):

            errores.append(
                "El CUIT debe contener exactamente 11 dígitos."
            )

        if (
            existe_cuit(
                clientes,
                cuit_nuevo,
            )
            or cuit_nuevo in clientes_archivo
        ):

            errores.append(
                "Ya existe un cliente registrado o detectado con ese CUIT."
            )

        if errores:

            for error in errores:

                st.error(
                    f"❌ {error}"
                )

        else:

            ahora = fecha_actual()

            nuevo_cliente = {

                "id":
                    generar_id(
                        clientes
                    ),

                "razon_social":
                    razon_social_nueva,

                "cuit":
                    cuit_nuevo,

                "email":
                    email_nuevo,

                "telefono":
                    telefono_nuevo,

                "direccion":
                    direccion_nueva,

                "observaciones":
                    observaciones_nuevas,

                "activo":
                    True,

                "origen":
                    "manual",

                "fecha_alta":
                    ahora,

                "fecha_modificacion":
                    ahora,
            }

            clientes.append(
                nuevo_cliente
            )

            if guardar_clientes(
                clientes
            ):

                st.success(
                    "✅ Cliente creado correctamente."
                )

                st.rerun()


# ============================================================
# VER INFORMACIÓN
# ============================================================

cliente_ver_id = st.session_state.get(
    "cliente_ver"
)

cliente_ver = None

if cliente_ver_id is not None:

    cliente_ver = buscar_cliente_por_id(
        clientes_efectivos,
        cliente_ver_id,
    )


if cliente_ver is not None:

    st.divider()

    st.html(
        """
        <div class="section-title">
            👁️ Información del cliente
        </div>
        """
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown("**Cliente**")

        st.write(
            cliente_ver.get(
                "razon_social",
                "—",
            )
            or "—"
        )

    with col2:

        st.markdown("**CUIT**")

        st.write(
            formatear_cuit(
                cliente_ver.get(
                    "cuit",
                    "",
                )
            )
            or "—"
        )

    with col3:

        st.markdown("**Estado**")

        if cliente_ver.get(
            "activo",
            True,
        ):

            st.success(
                "🟢 Activo"
            )

        else:

            st.warning(
                "⚪ Inactivo"
            )


    # ========================================================
    # ESTADO DE CUENTA
    # ========================================================

    st.html(
        """
        <div class="section-title">
            💰 Estado de cuenta
        </div>
        """
    )

    datos_estado = buscar_datos_cliente(
        cliente_ver,
        facturas,
    )

    facturado = datos_estado["facturado"]
    pagado = datos_estado["pagado"]
    deuda = datos_estado["deuda"]
    cantidad_facturas = datos_estado["cantidad_facturas"]
    cantidad_pendientes = datos_estado["cantidad_pendientes"]


    col1, col2, col3, col4 = st.columns(4)

    with col1:

        mostrar_tarjeta_kpi(
            "📄",
            "Facturado",
            f"${facturado:,.2f}",
        )

    with col2:

        mostrar_tarjeta_kpi(
            "🏦",
            "Pagado",
            f"${pagado:,.2f}",
        )

    with col3:

        mostrar_tarjeta_kpi(
            "💰",
            "Debe",
            f"${deuda:,.2f}",
        )

    with col4:

        mostrar_tarjeta_kpi(
            "📋",
            "Pendientes",
            f"{cantidad_pendientes:,}",
        )


    if deuda > 0.009:

        st.warning(
            f"💰 **SALDO A COBRAR**\n\n"
            f"## ${deuda:,.2f}"
        )

    else:

        st.success(
            "🟢 **CUENTA AL DÍA**\n\n"
            "$0,00"
        )


    # ========================================================
    # DATOS PRINCIPALES
    # ========================================================

    st.html(
        """
        <div class="section-title">
            👤 Datos del cliente
        </div>
        """
    )

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**Razón Social**")

        st.write(
            cliente_ver.get(
                "razon_social",
                "—",
            )
            or "—"
        )

        st.markdown("**CUIT**")

        st.write(
            formatear_cuit(
                cliente_ver.get(
                    "cuit",
                    "",
                )
            )
            or "—"
        )

        st.markdown("**Email**")

        st.write(
            cliente_ver.get(
                "email",
                "",
            )
            or "—"
        )

    with col2:

        st.markdown("**Teléfono**")

        st.write(
            cliente_ver.get(
                "telefono",
                "",
            )
            or "—"
        )

        st.markdown("**Dirección**")

        st.write(
            cliente_ver.get(
                "direccion",
                "",
            )
            or "—"
        )

        st.markdown("**Origen**")

        if cliente_ver.get(
            "origen"
        ) == "archivo":

            st.write(
                "📁 Detectado desde conciliación"
            )

        else:

            st.write(
                "✏️ Cliente cargado manualmente"
            )


    # ========================================================
    # FACTURAS
    # ========================================================

    st.html(
        f"""
        <div class="section-title">
            📄 Facturas del cliente ({cantidad_facturas:,})
        </div>
        """
    )

    facturas_cliente = obtener_facturas_cliente(
        cliente_ver,
        facturas,
    )

    if facturas_cliente.empty:

        st.info(
            "No hay facturas procesadas para este cliente."
        )

    else:

        columnas_facturas = [
            "Fechacomprobante",
            "Fecha comprobante",
            "Nro. deComprobante",
            "Nro. de Comprobante",
            "Razon Social",
            "Razón Social",
            "CUIT",
            "Total",
            "Importe",
            "Estado",
            "Fecha Pago",
            "Nro. Transacción",
        ]

        columnas_validas = []

        for columna in columnas_facturas:

            if (
                columna in facturas_cliente.columns
                and columna not in columnas_validas
            ):

                columnas_validas.append(
                    columna
                )

        if columnas_validas:

            mostrar_facturas = (
                facturas_cliente[
                    columnas_validas
                ].copy()
            )

        else:

            mostrar_facturas = (
                facturas_cliente.copy()
            )

        for columna in mostrar_facturas.columns:

            texto = str(
                columna
            ).lower()

            if (
                "total" in texto
                or "importe" in texto
            ):

                mostrar_facturas[
                    columna
                ] = pd.to_numeric(
                    mostrar_facturas[columna],
                    errors="coerce",
                )

        st.dataframe(
            mostrar_facturas,
            width="stretch",
            hide_index=True,
        )


    # ========================================================
    # OBSERVACIONES
    # ========================================================

    st.html(
        """
        <div class="section-title">
            📝 Observaciones
        </div>
        """
    )

    observaciones = cliente_ver.get(
        "observaciones",
        "",
    )

    if observaciones:

        st.info(
            observaciones
        )

    else:

        st.caption(
            "Sin observaciones."
        )


    # ========================================================
    # BOTONES
    # ========================================================

    col1, col2, col3 = st.columns(3)

    with col1:

        if st.button(
            "✏️ Editar cliente",
            key="editar_desde_info",
            type="primary",
            use_container_width=True,
        ):

            st.session_state[
                "cliente_editar"
            ] = cliente_ver_id

            st.session_state.pop(
                "cliente_ver",
                None,
            )

            st.rerun()

    with col2:

        if (
            cliente_ver.get(
                "origen"
            ) != "archivo"
        ):

            if st.button(
                "🗑️ Eliminar cliente",
                key="eliminar_desde_info",
                use_container_width=True,
            ):

                st.session_state[
                    "confirmar_eliminacion"
                ] = cliente_ver_id

                st.rerun()

        else:

            st.button(
                "📁 Cliente de conciliación",
                disabled=True,
                use_container_width=True,
            )

    with col3:

        if st.button(
            "✖️ Cerrar información",
            key="cerrar_info",
            use_container_width=True,
        ):

            st.session_state.pop(
                "cliente_ver",
                None,
            )

            st.rerun()


# ============================================================
# CONFIRMAR ELIMINACIÓN
# ============================================================

confirmar_eliminacion = st.session_state.get(
    "confirmar_eliminacion"
)

if confirmar_eliminacion is not None:

    cliente_eliminar = buscar_cliente_por_id(
        clientes,
        confirmar_eliminacion,
    )

    if cliente_eliminar:

        st.warning(
            f"⚠️ ¿Seguro que querés eliminar "
            f"**{cliente_eliminar.get('razon_social', 'este cliente')}**?"
        )

        st.caption(
            "Esto elimina el cliente de clientes.json. "
            "Las facturas y conciliaciones NO se eliminan."
        )

        col1, col2 = st.columns(2)

        with col1:

            if st.button(
                "🗑️ Sí, eliminar",
                key="confirmar_eliminar_cliente",
                type="primary",
                use_container_width=True,
            ):

                if eliminar_cliente(
                    clientes,
                    confirmar_eliminacion,
                ):

                    st.session_state.pop(
                        "confirmar_eliminacion",
                        None,
                    )

                    st.session_state.pop(
                        "cliente_ver",
                        None,
                    )

                    st.session_state.pop(
                        "cliente_editar",
                        None,
                    )

                    st.success(
                        "✅ Cliente eliminado correctamente."
                    )

                    st.rerun()

                else:

                    st.error(
                        "❌ No se pudo eliminar el cliente."
                    )

        with col2:

            if st.button(
                "Cancelar",
                key="cancelar_eliminacion",
                use_container_width=True,
            ):

                st.session_state.pop(
                    "confirmar_eliminacion",
                    None,
                )

                st.rerun()


# ============================================================
# EDITAR CLIENTE
# ============================================================

cliente_editar_id = st.session_state.get(
    "cliente_editar"
)

cliente_editar = None

if cliente_editar_id is not None:

    cliente_editar = buscar_cliente_por_id(
        clientes_efectivos,
        cliente_editar_id,
    )


if cliente_editar is not None:

    st.divider()

    st.html(
        """
        <div class="section-title">
            ✏️ Editar cliente
        </div>
        """
    )

    if cliente_editar.get(
        "origen"
    ) == "archivo":

        st.info(
            "📁 Este cliente fue detectado desde la conciliación. "
            "Al guardar sus datos se registrará también en clientes.json."
        )

    with st.form(
        f"form_editar_{cliente_editar_id}"
    ):

        col1, col2 = st.columns(2)

        with col1:

            razon_social_editar = st.text_input(
                "Razón Social *",
                value=str(
                    cliente_editar.get(
                        "razon_social",
                        "",
                    )
                ),
            )

            cuit_editar = st.text_input(
                "CUIT *",
                value=formatear_cuit(
                    cliente_editar.get(
                        "cuit",
                        "",
                    )
                ),
            )

            email_editar = st.text_input(
                "Email",
                value=str(
                    cliente_editar.get(
                        "email",
                        "",
                    )
                ),
            )

        with col2:

            telefono_editar = st.text_input(
                "Teléfono",
                value=str(
                    cliente_editar.get(
                        "telefono",
                        "",
                    )
                ),
            )

            direccion_editar = st.text_input(
                "Dirección",
                value=str(
                    cliente_editar.get(
                        "direccion",
                        "",
                    )
                ),
            )

            observaciones_editar = st.text_area(
                "Observaciones",
                value=str(
                    cliente_editar.get(
                        "observaciones",
                        "",
                    )
                ),
                height=100,
            )

        col1, col2 = st.columns(2)

        with col1:

            guardar_cambios = (
                st.form_submit_button(
                    "💾 Guardar cambios",
                    type="primary",
                    use_container_width=True,
                )
            )

        with col2:

            cancelar_edicion = (
                st.form_submit_button(
                    "Cancelar",
                    use_container_width=True,
                )
            )


    if cancelar_edicion:

        st.session_state.pop(
            "cliente_editar",
            None,
        )

        st.rerun()


    if guardar_cambios:

        errores = []

        razon_social_editar = (
            razon_social_editar.strip()
        )

        cuit_editar = normalizar_cuit(
            cuit_editar
        )

        email_editar = email_editar.strip()
        telefono_editar = telefono_editar.strip()
        direccion_editar = direccion_editar.strip()
        observaciones_editar = observaciones_editar.strip()

        if not razon_social_editar:

            errores.append(
                "La Razón Social es obligatoria."
            )

        if not validar_cuit(
            cuit_editar
        ):

            errores.append(
                "El CUIT debe contener exactamente 11 dígitos."
            )

        if existe_cuit(
            clientes,
            cuit_editar,
            excluir_id=(
                cliente_editar_id
                if cliente_editar.get(
                    "origen"
                ) != "archivo"
                else None
            ),
        ):

            errores.append(
                "Otro cliente ya utiliza ese CUIT."
            )

        if (
            cliente_editar.get(
                "origen"
            ) == "archivo"
        ):

            for item in clientes:

                if normalizar_cuit(
                    item.get(
                        "cuit",
                        "",
                    )
                ) == cuit_editar:

                    errores.append(
                        "Otro cliente registrado ya utiliza ese CUIT."
                    )

                    break

        if errores:

            for error in errores:

                st.error(
                    f"❌ {error}"
                )

        else:

            actualizado = actualizar_cliente(
                clientes=clientes,
                cliente_id=cliente_editar_id,
                razon_social=razon_social_editar,
                cuit=cuit_editar,
                email=email_editar,
                telefono=telefono_editar,
                direccion=direccion_editar,
                observaciones=observaciones_editar,
            )

            if actualizado:

                st.session_state.pop(
                    "cliente_editar",
                    None,
                )

                cliente_actualizado = None

                for item in clientes:

                    if normalizar_cuit(
                        item.get(
                            "cuit",
                            "",
                        )
                    ) == cuit_editar:

                        cliente_actualizado = item
                        break

                if cliente_actualizado:

                    st.session_state[
                        "cliente_ver"
                    ] = cliente_actualizado.get(
                        "id"
                    )

                st.success(
                    "✅ Cliente actualizado correctamente."
                )

                st.rerun()

            else:

                st.error(
                    "❌ No se pudo actualizar el cliente."
                )


# ============================================================
# LISTADO
# ============================================================

with tab_lista:

    st.html(
        """
        <div class="section-title">
            👥 Gestión de clientes
        </div>
        """
    )

    col1, col2 = st.columns(
        [2, 1]
    )

    with col1:

        busqueda = st.text_input(
            "🔎 Buscar",
            placeholder="Buscar por Razón Social o CUIT...",
        )

    with col2:

        filtro_estado = st.selectbox(
            "Estado",
            [
                "Todos",
                "Activos",
                "Inactivos",
            ],
        )


    # ========================================================
    # FILTRAR
    # ========================================================

    clientes_filtrados = []

    texto_busqueda = (
        busqueda.strip().lower()
        if busqueda
        else ""
    )

    for cliente in clientes_efectivos:

        nombre = str(
            cliente.get(
                "razon_social",
                "",
            )
        )

        cuit_cliente = normalizar_cuit(
            cliente.get(
                "cuit",
                "",
            )
        )

        activo = cliente.get(
            "activo",
            True,
        )

        if texto_busqueda:

            if (
                texto_busqueda not in nombre.lower()
                and texto_busqueda not in cuit_cliente
            ):

                continue

        if (
            filtro_estado == "Activos"
            and not activo
        ):

            continue

        if (
            filtro_estado == "Inactivos"
            and activo
        ):

            continue

        clientes_filtrados.append(
            cliente
        )


    st.caption(
        f"Mostrando "
        f"{len(clientes_filtrados):,} "
        f"de "
        f"{len(clientes_efectivos):,} clientes."
    )


    if not clientes_filtrados:

        st.info(
            "ℹ️ No hay clientes que coincidan con la búsqueda."
        )


    # ========================================================
    # LISTADO
    # ========================================================

    for cliente in clientes_filtrados:

        cliente_id = cliente.get(
            "id"
        )

        razon_social = str(
            cliente.get(
                "razon_social",
                "",
            )
        ).strip()

        if not razon_social:

            razon_social = (
                "Cliente sin razón social"
            )

        cuit = cliente.get(
            "cuit",
            "",
        )

        activo = cliente.get(
            "activo",
            True,
        )

        origen_archivo = (
            cliente.get(
                "origen"
            ) == "archivo"
        )


        # ====================================================
        # ESTADO DE CUENTA
        # ====================================================

        datos_estado = buscar_datos_cliente(
            cliente,
            facturas,
        )

        deuda = datos_estado["deuda"]

        pagado = datos_estado["pagado"]

        facturado = datos_estado["facturado"]

        cantidad_facturas = (
            datos_estado[
                "cantidad_facturas"
            ]
        )

        cantidad_pendientes = (
            datos_estado[
                "cantidad_pendientes"
            ]
        )


        # ====================================================
        # TARJETA
        # ====================================================

        st.html(
            f"""
            <div class="cliente-card">

                <div class="cliente-card-title">
                    {html.escape(razon_social)}
                </div>

                <div class="cliente-card-cuit">
                    CUIT: {html.escape(formatear_cuit(cuit) or "—")}
                </div>

            </div>
            """
        )


        # ----------------------------------------------------
        # ESTADO
        # ----------------------------------------------------

        if activo:

            st.success(
                "🟢 Activo"
            )

        else:

            st.warning(
                "⚪ Inactivo"
            )


        # ----------------------------------------------------
        # INFORMACIÓN
        # ----------------------------------------------------

        col1, col2, col3, col4 = st.columns(4)

        with col1:

            mostrar_tarjeta_kpi(
                "💰",
                "Facturado",
                f"${facturado:,.2f}",
            )

        with col2:

            mostrar_tarjeta_kpi(
                "🏦",
                "Pagado",
                f"${pagado:,.2f}",
            )

        with col3:

            mostrar_tarjeta_kpi(
                "💰",
                "Debe",
                f"${deuda:,.2f}",
            )

        with col4:

            mostrar_tarjeta_kpi(
                "📋",
                "Pendientes",
                f"{cantidad_pendientes:,}",
            )


        # ----------------------------------------------------
        # INFORMACIÓN ADICIONAL
        # ----------------------------------------------------

        st.caption(
            f"📄 Total de facturas: "
            f"{cantidad_facturas:,}"
        )

        if origen_archivo:

            st.caption(
                "📁 Cliente detectado automáticamente desde conciliación"
            )

        else:

            st.caption(
                "✏️ Cliente registrado manualmente"
            )


        # ----------------------------------------------------
        # BOTONES
        # ----------------------------------------------------

        b1, b2, b3 = st.columns(3)

        with b1:

            ver = st.button(
                "👁️ Ver",
                key=f"ver_{cliente_id}",
                use_container_width=True,
            )

        with b2:

            editar = st.button(
                "✏️ Editar",
                key=f"editar_{cliente_id}",
                use_container_width=True,
            )

        with b3:

            if origen_archivo:

                eliminar = False

                st.button(
                    "📁 Archivo",
                    key=f"archivo_{cliente_id}",
                    disabled=True,
                    use_container_width=True,
                )

            else:

                eliminar = st.button(
                    "🗑️ Eliminar",
                    key=f"eliminar_{cliente_id}",
                    use_container_width=True,
                )


        # ----------------------------------------------------
        # VER
        # ----------------------------------------------------

        if ver:

            st.session_state[
                "cliente_ver"
            ] = cliente_id

            st.session_state.pop(
                "cliente_editar",
                None,
            )

            st.session_state.pop(
                "confirmar_eliminacion",
                None,
            )

            st.rerun()


        # ----------------------------------------------------
        # EDITAR
        # ----------------------------------------------------

        if editar:

            st.session_state[
                "cliente_editar"
            ] = cliente_id

            st.session_state.pop(
                "cliente_ver",
                None,
            )

            st.session_state.pop(
                "confirmar_eliminacion",
                None,
            )

            st.rerun()


        # ----------------------------------------------------
        # ELIMINAR
        # ----------------------------------------------------

        if eliminar:

            st.session_state[
                "confirmar_eliminacion"
            ] = cliente_id

            st.session_state.pop(
                "cliente_ver",
                None,
            )

            st.session_state.pop(
                "cliente_editar",
                None,
            )

            st.rerun()


# ============================================================
# FIN
# ============================================================

st.divider()

st.caption(
    "Gestión de clientes · Sistema de conciliación"
)

